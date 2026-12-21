"""Telegram bot integration for Patoli MotoHub.

Maintenance Rule: Any addition, modification, or removal of Telegram bot
commands, outbound alerts, or automated Telegram messages MUST also update
the "Telegram Actions" tab in static/index.html in the same change.
"""

import logging
import os
import re
import threading
import subprocess
import time
from flask import Blueprint, jsonify
from modules.system_info import get_battery, get_storage, get_ram, get_device, get_cpu_percent
from modules.system_monitor import execute_power_command
from modules.db_backup import cleanup_backup_dir, create_database_backup_zip
from modules.torrents import parse_torrent_list
from modules.torrent_notifier import start_torrent_monitor

logger = logging.getLogger(__name__)
POWER_CONFIRM_TTL_SECONDS = 45.0
_pending_power_confirmations = {}
_power_confirm_lock = threading.Lock()

bp = Blueprint("telegram_bot", __name__, url_prefix="/api/v1/telegram")

# --- CONFIGURATION ---
def is_bot_enabled():
    raw = os.environ.get("TELGRAM_BOT_ENABLE")
    if raw is None or not raw.strip():
        return True
    normalized = raw.strip().lower()
    if normalized in ("true", "1", "yes", "on"):
        return True
    if normalized in ("false", "0", "no", "off"):
        return False
    raise RuntimeError("TELGRAM_BOT_ENABLE must be a boolean value (true/false)")


def required_env(name):
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(f"Required environment variable {name} is not set")
    return value


BOT_TOKEN = None
ALLOWED_USER_ID = None
DOWNLOAD_DIR = None
TRANSMISSION_REMOTE = None
types = None

MAGNET_REGEX = re.compile(r"(magnet:\?xt=urn:[a-zA-Z0-9]+:[a-zA-Z0-9]{32,40}[^\s]*)")

bot = None
_bot_started = False


def is_authorized(message):
    if not (message.from_user and message.from_user.id == ALLOWED_USER_ID):
        return False
    expected_chat = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if expected_chat and message.chat and str(message.chat.id) != expected_chat:
        return False
    return True


def is_authorized_power(chat_id, user_id):
    if user_id != ALLOWED_USER_ID:
        return False
    expected_chat = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if expected_chat and str(chat_id) != expected_chat:
        return False
    return True


def _abort_pending_power_if_any(chat_id, reason="new command"):
    with _power_confirm_lock:
        pending = _pending_power_confirmations.pop(chat_id, None)
    if pending:
        label = "Device Shut Down" if pending["action"] == "shutdown" else "Device Restart"
        logger.info("Aborted pending %s for chat_id=%s (%s).", label, chat_id, reason)
        if bot is not None:
            bot.send_message(
                chat_id,
                f"❌ Pending {label} cancelled ({reason}).",
                reply_markup=main_menu_keyboard(),
            )


def main_menu_keyboard():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    markup.add(
        types.KeyboardButton("Start Torrent Download"),
        types.KeyboardButton("Get Torrents Status"),
        types.KeyboardButton("Delete Torrent"),
        types.KeyboardButton("Get Device Info"),
        types.KeyboardButton("DB Backup"),
        types.KeyboardButton("Device Shut Down"),
        types.KeyboardButton("Device Restart"),
    )
    return markup


def format_device_info():
    try:
        bat = get_battery()
        storage_list = get_storage()
        ram = get_ram()
        dev = get_device()

        lines = ["📱 *Device Status & Info*\n"]
        
        # Device & Network
        ip = dev.get("phone_ip", {})
        lines.append("📲 *Device & Network:*")
        lines.append(f"• Model: *{dev.get('model')}* ({dev.get('manufacturer')})")
        lines.append(f"• Android: `{dev.get('android_version')}` | Kernel: `{dev.get('kernel')}`")
        lines.append(f"• Uptime: `{dev.get('uptime')}`")
        lines.append(f"• Phone IP (IPv4): `{ip.get('ipv4', 'N/A')}`")
        lines.append(f"• Phone IP (IPv6): `{ip.get('ipv6', 'N/A')}`\n")
        
        # Battery
        lines.append("🔋 *Battery:*")
        lines.append(f"• Level: *{bat.get('level')}%* ({bat.get('status')})")
        lines.append(f"• Temp: `{bat.get('temp_c')}°C` | Voltage: `{bat.get('voltage_v')}V`")
        lines.append(f"• Health: {bat.get('health')}\n")

        # Storage
        lines.append("💾 *Storage:*")
        if storage_list:
            for vol in storage_list:
                lines.append(f"• *{vol.get('name')}*: {vol.get('total_gb')} GB total / {vol.get('used_gb')} GB used ({vol.get('percent')}%)")
        else:
            lines.append("• No storage volumes detected")
        lines.append("")

        # RAM
        lines.append("🧠 *RAM:*")
        lines.append(f"• Total: `{ram.get('total_gb')} GB` | Used: `{ram.get('used_gb')} GB` ({ram.get('percent')}%)")
        lines.append(f"• Available: `{ram.get('avail_gb')} GB`\n")

        # CPU
        cpu_pct = dev.get("cpu_percent")
        if cpu_pct is None:
            cpu_pct = get_cpu_percent()
        cpu_display = f"{cpu_pct}%" if cpu_pct is not None else "N/A"
        lines.append("⚙️ *CPU:*")
        lines.append(f"• Usage: `{cpu_display}`")

        # Dashboard URLs
        ipv4 = (ip.get("ipv4") or "").strip()
        lines.append("\n🌐 *Dashboard URLs:*")
        if ipv4 and ipv4 != "N/A":
            lines.append(f"• Device Monitor: http://{ipv4}:8080")
            lines.append(f"• Finance Status Tracker: http://{ipv4}:8080/finance-status")
        else:
            lines.append("• Unavailable (no active IPv4 address)")

        return "\n".join(lines)
    except Exception as e:
        return f"❌ Failed to fetch device info:\n`{str(e)}`"


def format_torrent_status():
    try:
        proc = subprocess.run(
            [TRANSMISSION_REMOTE, "-l"],
            capture_output=True,
            text=True,
            timeout=5,
        )
        if proc.returncode != 0:
            return f"❌ Transmission Error:\n`{proc.stderr.strip() or 'Daemon not running'}`"

        lines = proc.stdout.strip().splitlines()
        if len(lines) <= 2:
            return "📭 *Torrent Queue Empty*\nNo active or queued downloads."

        formatted = ["📥 *Active Torrents:*"]
        # Skip header (index 0) and summary footer (last line)
        for line in lines[1:-1]:
            parts = line.split()
            if len(parts) >= 9:
                tid = parts[0].replace("*", "")
                done = parts[1]
                eta = f"{parts[4]} {parts[5]}" if parts[4] not in ("Done", "Unknown") else parts[4]
                down = parts[-4]
                status = parts[-2]
                name = " ".join(parts[8:]) if len(parts) > 9 else parts[-1]
                if len(formatted) > 1:
                    formatted.append("")
                formatted.append(
                    f"• *[{tid}]* `{name}`\n"
                    f"  Progress: *{done}* | Speed: `{down} KB/s` | ETA: `{eta}` ({status})"
                )

        summary = lines[-1].strip()
        formatted.append(f"\n`{summary}`")
        return "\n".join(formatted)
    except Exception as e:
        return f"❌ Failed to fetch status:\n`{str(e)}`"


def start_magnet_download(message):
    if not is_authorized(message):
        return

    text = (message.text or "").strip()

    # Allow user to cancel or switch command cleanly
    if text == "Get Torrents Status":
        bot.send_message(
            message.chat.id,
            format_torrent_status(),
            parse_mode="Markdown",
            reply_markup=main_menu_keyboard(),
        )
        return
    if text in ("Get Device Info", "/deviceinfo"):
        bot.send_message(
            message.chat.id,
            format_device_info(),
            parse_mode="Markdown",
            reply_markup=main_menu_keyboard(),
        )
        return
    if text in ("Delete Torrent", "/delete"):
        prompt_delete_torrent(message)
        return
    if text in ("DB Backup", "/dbbackup"):
        handle_db_backup(message)
        return

    matches = MAGNET_REGEX.findall(text)
    if not matches:
        msg = bot.send_message(
            message.chat.id,
            "⚠️ Invalid magnet link. Please send a valid link starting with `magnet:?xt=...` (or tap a menu button below):",
            parse_mode="Markdown",
            reply_markup=main_menu_keyboard(),
        )
        bot.register_next_step_handler(msg, start_magnet_download)
        return

    os.makedirs(DOWNLOAD_DIR, exist_ok=True)
    for magnet in matches:
        res = subprocess.run(
            [TRANSMISSION_REMOTE, "-a", magnet, "-w", DOWNLOAD_DIR],
            capture_output=True,
            text=True,
        )
        if res.returncode == 0:
            bot.send_message(
                message.chat.id,
                f"✅ *Download Process Started!*\nSaved to: `{DOWNLOAD_DIR}`",
                parse_mode="Markdown",
                reply_markup=main_menu_keyboard(),
            )
        else:
            bot.send_message(
                message.chat.id,
                f"❌ *Failed to Start Download:*\n`{res.stderr.strip()}`",
                parse_mode="Markdown",
                reply_markup=main_menu_keyboard(),
            )


def prompt_delete_torrent(message):
    if not is_authorized(message):
        return
    msg = bot.send_message(
        message.chat.id,
        "🗑️ Send the torrent ID to remove it and delete its downloaded files:",
        reply_markup=main_menu_keyboard(),
    )
    bot.register_next_step_handler(msg, delete_torrent)


def delete_torrent(message):
    if not is_authorized(message):
        return

    text = (message.text or "").strip()
    if text in ("Get Torrents Status", "/status"):
        handle_status(message)
        return
    if text in ("Start Torrent Download", "/download"):
        handle_download_prompt(message)
        return
    if text in ("Delete Torrent", "/delete"):
        prompt_delete_torrent(message)
        return
    if text in ("DB Backup", "/dbbackup"):
        handle_db_backup(message)
        return
    if not re.fullmatch(r"[1-9]\d*", text):
        msg = bot.send_message(
            message.chat.id,
            "⚠️ Enter a positive numeric torrent ID, or use a menu button to cancel.",
            reply_markup=main_menu_keyboard(),
        )
        bot.register_next_step_handler(msg, delete_torrent)
        return

    try:
        result = subprocess.run(
            [TRANSMISSION_REMOTE, "-t", text, "--remove-and-delete"],
            capture_output=True,
            text=True,
            timeout=15,
        )
    except FileNotFoundError:
        response = "❌ transmission-remote binary not found."
    except subprocess.TimeoutExpired:
        response = "❌ Timed out while removing the torrent."
    else:
        if result.returncode == 0:
            response = f"✅ Torrent {text} and its downloaded files were removed."
        else:
            error = result.stderr.strip() or result.stdout.strip() or "Transmission did not remove the torrent."
            response = f"❌ Failed to remove torrent {text}: {error}"

    bot.send_message(
        message.chat.id,
        response,
        reply_markup=main_menu_keyboard(),
    )


def handle_start(message):
    if not is_authorized(message):
        return
    _abort_pending_power_if_any(message.chat.id)

    # Register native Telegram "/" commands menu
    bot.set_my_commands([
        types.BotCommand("download", "Start torrent download via magnet link"),
        types.BotCommand("status", "Get current torrents status"),
        types.BotCommand("delete", "Remove a torrent and its downloaded files"),
        types.BotCommand("deviceinfo", "Get battery, storage, and RAM device info"),
        types.BotCommand("dbbackup", "Create and download PostgreSQL database backup"),
        types.BotCommand("shutdown", "Shut down the device (requires confirmation)"),
        types.BotCommand("restart", "Restart the device (requires confirmation)"),
    ])

    bot.send_message(
        message.chat.id,
        "🤖 *Patoli Moto Hub Bot Ready*\nChoose a command below or paste a magnet link directly:",
        parse_mode="Markdown",
        reply_markup=main_menu_keyboard(),
    )


def handle_download_prompt(message):
    if not is_authorized(message):
        return
    _abort_pending_power_if_any(message.chat.id)
    msg = bot.send_message(
        message.chat.id,
        "🧲 Please send the *magnet link* now:",
        parse_mode="Markdown",
    )
    bot.register_next_step_handler(msg, start_magnet_download)


def handle_status(message):
    if not is_authorized(message):
        return
    _abort_pending_power_if_any(message.chat.id)
    bot.send_message(
        message.chat.id,
        format_torrent_status(),
        parse_mode="Markdown",
        reply_markup=main_menu_keyboard(),
    )


def handle_device_info(message):
    if not is_authorized(message):
        return
    _abort_pending_power_if_any(message.chat.id)
    bot.send_message(
        message.chat.id,
        format_device_info(),
        parse_mode="Markdown",
        reply_markup=main_menu_keyboard(),
    )


def handle_db_backup(message):
    if not is_authorized(message):
        return
    _abort_pending_power_if_any(message.chat.id)
    if not os.environ.get("FINANCE_API_TOKEN", "").strip():
        bot.send_message(
            message.chat.id,
            "❌ DB Backup failed:\nFINANCE_API_TOKEN is not configured. Set FINANCE_API_TOKEN in the environment to encrypt DB backups.",
            reply_markup=main_menu_keyboard(),
        )
        return
    bot.send_message(message.chat.id, "🗄️ Generating encrypted PostgreSQL database backup...")
    temp_dir = None
    try:
        backup = create_database_backup_zip()
        temp_dir = backup["temp_dir"]
        with open(backup["zip_path"], "rb") as doc:
            bot.send_document(
                message.chat.id,
                doc,
                caption=f"✅ Encrypted PostgreSQL backup `{backup['zip_name']}` (encrypted with `FINANCE_API_TOKEN`).",
                parse_mode="Markdown",
                reply_markup=main_menu_keyboard(),
            )
    except Exception as exc:
        bot.send_message(
            message.chat.id,
            f"❌ DB Backup failed:\n{exc}",
            reply_markup=main_menu_keyboard(),
        )
    finally:
        cleanup_backup_dir(temp_dir)


def handle_power_request(message, action):
    chat_id = message.chat.id if message.chat else None
    user_id = message.from_user.id if message.from_user else None
    if not is_authorized_power(chat_id, user_id):
        logger.warning("Unauthorized power '%s' request from user_id=%s chat_id=%s.", action, user_id, chat_id)
        return

    with _power_confirm_lock:
        _pending_power_confirmations[chat_id] = {
            "action": action,
            "expires_at": time.monotonic() + POWER_CONFIRM_TTL_SECONDS,
        }

    label = "Device Shut Down" if action == "shutdown" else "Device Restart"
    confirm_label = "⚠️ Confirm Shut Down" if action == "shutdown" else "🔄 Confirm Restart"
    logger.info("Initiated %s confirmation prompt for chat_id=%s (TTL=%ss).", label, chat_id, int(POWER_CONFIRM_TTL_SECONDS))

    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton(confirm_label, callback_data=f"power_confirm:{action}"),
        types.InlineKeyboardButton("❌ Cancel", callback_data=f"power_cancel:{action}"),
    )
    bot.send_message(
        chat_id,
        f"⚠️ *Confirm {label}*\nAre you sure you want to {action} the device? This confirmation expires in {int(POWER_CONFIRM_TTL_SECONDS)} seconds.",
        parse_mode="Markdown",
        reply_markup=markup,
    )


def handle_shutdown_prompt(message):
    handle_power_request(message, "shutdown")


def handle_restart_prompt(message):
    handle_power_request(message, "restart")


def handle_power_callback(call):
    chat_id = call.message.chat.id if (call.message and call.message.chat) else None
    user_id = call.from_user.id if call.from_user else None
    if not is_authorized_power(chat_id, user_id):
        logger.warning("Unauthorized power callback '%s' from user_id=%s chat_id=%s.", call.data, user_id, chat_id)
        if bot is not None:
            bot.answer_callback_query(call.id, "Unauthorized.")
        return

    data = call.data or ""
    if ":" not in data:
        return
    verb, action = data.split(":", 1)
    if action not in ("shutdown", "restart"):
        return
    label = "Device Shut Down" if action == "shutdown" else "Device Restart"

    if verb == "power_cancel":
        with _power_confirm_lock:
            _pending_power_confirmations.pop(chat_id, None)
        logger.info("User cancelled %s for chat_id=%s.", label, chat_id)
        bot.answer_callback_query(call.id, f"{label} cancelled.")
        bot.send_message(chat_id, f"❌ {label} cancelled.", reply_markup=main_menu_keyboard())
        return

    if verb == "power_confirm":
        with _power_confirm_lock:
            pending = _pending_power_confirmations.pop(chat_id, None)

        if not pending or pending.get("action") != action:
            logger.info("Ignored missing/mismatched %s confirmation for chat_id=%s.", label, chat_id)
            bot.answer_callback_query(call.id, "Confirmation no longer active.")
            bot.send_message(chat_id, f"⏱️ {label} confirmation is no longer active. Action aborted.", reply_markup=main_menu_keyboard())
            return

        if time.monotonic() > pending["expires_at"]:
            logger.info("Expired %s confirmation for chat_id=%s.", label, chat_id)
            bot.answer_callback_query(call.id, "Confirmation expired.")
            bot.send_message(chat_id, f"⏱️ {label} confirmation expired. Action aborted.", reply_markup=main_menu_keyboard())
            return

        logger.info("Confirmed %s for chat_id=%s; sending final notice and executing.", label, chat_id)
        bot.answer_callback_query(call.id, f"Confirmed {label}.")
        final_msg = "🛑 Shutting down system now..." if action == "shutdown" else "🔄 Restarting system now..."
        bot.send_message(chat_id, final_msg, reply_markup=main_menu_keyboard())

        ok, detail = execute_power_command(action)
        if not ok:
            logger.error("%s execution failed for chat_id=%s: %s", label, chat_id, detail)
            bot.send_message(chat_id, f"❌ {label} failed:\n{detail}", reply_markup=main_menu_keyboard())


def handle_delete_prompt(message):
    if is_authorized(message):
        _abort_pending_power_if_any(message.chat.id)
    prompt_delete_torrent(message)


# Fallback: if you paste a magnet link directly without pressing Command 1 first
def handle_direct_magnet(message):
    if is_authorized(message):
        _abort_pending_power_if_any(message.chat.id)
    start_magnet_download(message)


def _register_handlers():
    bot.message_handler(commands=["start", "help"])(handle_start)
    bot.message_handler(commands=["download"])(handle_download_prompt)
    bot.message_handler(func=lambda m: m.text == "Start Torrent Download")(handle_download_prompt)
    bot.message_handler(commands=["status"])(handle_status)
    bot.message_handler(func=lambda m: m.text == "Get Torrents Status")(handle_status)
    bot.message_handler(commands=["deviceinfo"])(handle_device_info)
    bot.message_handler(func=lambda m: m.text == "Get Device Info")(handle_device_info)
    bot.message_handler(commands=["delete"])(handle_delete_prompt)
    bot.message_handler(func=lambda m: m.text == "Delete Torrent")(handle_delete_prompt)
    bot.message_handler(commands=["dbbackup"])(handle_db_backup)
    bot.message_handler(func=lambda m: m.text == "DB Backup")(handle_db_backup)
    bot.message_handler(commands=["shutdown"])(handle_shutdown_prompt)
    bot.message_handler(func=lambda m: m.text == "Device Shut Down")(handle_shutdown_prompt)
    bot.message_handler(commands=["restart"])(handle_restart_prompt)
    bot.message_handler(func=lambda m: m.text == "Device Restart")(handle_restart_prompt)
    bot.callback_query_handler(func=lambda c: bool(c.data and c.data.startswith("power_")))(handle_power_callback)
    bot.message_handler(func=lambda m: bool(m.text and MAGNET_REGEX.search(m.text)))(handle_direct_magnet)


def _configure_bot():
    global BOT_TOKEN, ALLOWED_USER_ID, DOWNLOAD_DIR, TRANSMISSION_REMOTE, bot, types
    import telebot
    from telebot import types as telebot_types

    BOT_TOKEN = required_env("BOT_TOKEN")
    try:
        ALLOWED_USER_ID = int(required_env("ALLOWED_USER_ID"))
    except ValueError as exc:
        raise RuntimeError("ALLOWED_USER_ID must be a numeric Telegram user ID") from exc
    DOWNLOAD_DIR = required_env("DOWNLOAD_DIR")
    TRANSMISSION_REMOTE = required_env("TRANSMISSION_REMOTE")
    types = telebot_types
    bot = telebot.TeleBot(BOT_TOKEN)
    _register_handlers()


def _run_polling():
    bot.infinity_polling(timeout=60, long_polling_timeout=60)


def _fetch_torrents_for_notifier():
    if not TRANSMISSION_REMOTE:
        return []
    proc = subprocess.run(
        [TRANSMISSION_REMOTE, "-l"],
        capture_output=True,
        text=True,
        timeout=5,
    )
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or "Transmission daemon not reachable")
    return parse_torrent_list(proc.stdout)


def _send_torrent_completion_message(text):
    if bot is not None and ALLOWED_USER_ID is not None:
        bot.send_message(ALLOWED_USER_ID, text, parse_mode="Markdown")


def send_startup_device_info():
    """Send an application-started Telegram message with Device Info when enabled."""
    try:
        if not is_bot_enabled():
            return False
        if bot is None or ALLOWED_USER_ID is None:
            return False
        summary = format_device_info()
        bot.send_message(
            ALLOWED_USER_ID,
            f"🚀 *Application Started*\n\n{summary}",
            parse_mode="Markdown",
        )
        return True
    except Exception:
        logging.getLogger(__name__).exception(
            "Failed to send startup Device Info notification via Telegram."
        )
        return False


def init_bot():
    global _bot_started
    if not is_bot_enabled():
        return
    if not _bot_started:
        _bot_started = True
        thread = threading.Thread(target=_run_polling, daemon=True)
        thread.start()
        if ALLOWED_USER_ID is not None:
            start_torrent_monitor(
                _fetch_torrents_for_notifier,
                _send_torrent_completion_message,
                poll_interval_seconds=15,
            )


@bp.get("/status")
def bot_api_status():
    return jsonify({"running": _bot_started, "enabled": is_bot_enabled()})


# Automatically launch the Telegram listener when enabled (default: true)
if is_bot_enabled():
    _configure_bot()
    init_bot()