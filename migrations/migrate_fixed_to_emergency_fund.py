import logging
from modules.financial_status import DatabaseUnavailableError, _get_ready_connection

logger = logging.getLogger(__name__)


def run_migration():
    """Reassociate any Fixed snapshots to Emergency Fund and remove Fixed from type_of_fund."""
    try:
        conn = _get_ready_connection()
    except DatabaseUnavailableError as exc:
        logger.warning("Skipping Fixed fund-type migration (database unavailable): %s", exc)
        return {"migrated": False, "reassociated": 0, "merged": 0, "skipped": True}

    try:
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute("SELECT id FROM type_of_fund WHERE name = %s", ("Fixed",))
                fixed_row = cur.fetchone()
                if fixed_row is None:
                    return {"migrated": False, "reassociated": 0, "merged": 0, "skipped": False}
                fixed_id = fixed_row[0]

                cur.execute(
                    "INSERT INTO type_of_fund (name) VALUES (%s) ON CONFLICT (name) DO NOTHING",
                    ("Emergency Fund",),
                )
                cur.execute("SELECT id FROM type_of_fund WHERE name = %s", ("Emergency Fund",))
                emergency_id = cur.fetchone()[0]

                # Merge any (year_month, asset_class_type_id) collisions into Emergency Fund
                cur.execute(
                    """
                    UPDATE financial_status AS ef
                    SET current_status = ef.current_status + fx.current_status,
                        last_updated_time = CURRENT_TIMESTAMP
                    FROM financial_status AS fx
                    WHERE ef.type_of_fund_id = %s
                      AND fx.type_of_fund_id = %s
                      AND ef.year_month = fx.year_month
                      AND ef.asset_class_type_id = fx.asset_class_type_id
                    """,
                    (emergency_id, fixed_id),
                )
                merged_count = cur.rowcount or 0

                if merged_count:
                    cur.execute(
                        """
                        DELETE FROM financial_status AS fx
                        USING financial_status AS ef
                        WHERE fx.type_of_fund_id = %s
                          AND ef.type_of_fund_id = %s
                          AND fx.year_month = ef.year_month
                          AND fx.asset_class_type_id = ef.asset_class_type_id
                        """,
                        (fixed_id, emergency_id),
                    )

                # Reassociate all remaining Fixed rows to Emergency Fund
                cur.execute(
                    """
                    UPDATE financial_status
                    SET type_of_fund_id = %s,
                        last_updated_time = CURRENT_TIMESTAMP
                    WHERE type_of_fund_id = %s
                    """,
                    (emergency_id, fixed_id),
                )
                reassociated_count = cur.rowcount or 0

                cur.execute("DELETE FROM type_of_fund WHERE id = %s", (fixed_id,))

        return {
            "migrated": True,
            "reassociated": reassociated_count,
            "merged": merged_count,
            "skipped": False,
        }
    except Exception as exc:
        logger.warning("Fixed fund-type migration failed gracefully: %s", exc)
        return {"migrated": False, "reassociated": 0, "merged": 0, "skipped": True}
    finally:
        conn.close()


if __name__ == "__main__":
    run_migration()
