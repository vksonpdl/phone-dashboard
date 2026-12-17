# API Contract: Telegram Bot Status

**Endpoint**: `GET /api/telegram/status`

## Responses

### When Enabled (`TELGRAM_BOT_ENABLE` unset or `true`)
- **Status**: `200 OK`
- **Body**:
  ```json
  {
    "running": true,
    "enabled": true
  }
  ```

### When Disabled (`TELGRAM_BOT_ENABLE=false`)
- **Status**: `200 OK`
- **Body**:
  ```json
  {
    "running": false,
    "enabled": false
  }
  ```
