
import sqlite3
from contextlib import closing
from pathlib import Path

DATABASE_PATH = Path(__file__).resolve().with_name(
    "the_final_edict.db"
)


def initialize_database() -> None:
    """Create the database and initialize its tables."""

    with closing(sqlite3.connect(DATABASE_PATH)) as connection, connection:
        connection.execute(
            """
                CREATE TABLE IF NOT EXISTS license_acceptance (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    accepted INTEGER NOT NULL DEFAULT 0
                        CHECK (accepted IN (0, 1)),
                    accepted_at TEXT
                )
                """
        )

        connection.execute(
            """
                INSERT OR IGNORE INTO license_acceptance (id)
                VALUES (1)
                """
        )


def is_license_accepted() -> bool:
    """Return whether the license has been accepted."""

    with closing(sqlite3.connect(DATABASE_PATH)) as connection:
        result = connection.execute(
            """
            SELECT accepted
            FROM license_acceptance
            WHERE id = 1
            """
        ).fetchone()

    return bool(result and result[0])


def accept_license() -> None:
    """Save license acceptance and its timestamp."""

    with closing(sqlite3.connect(DATABASE_PATH)) as connection, connection:
        connection.execute(
            """
                UPDATE license_acceptance
                SET accepted = 1,
                    accepted_at = CURRENT_TIMESTAMP
                WHERE id = 1
                """
        )
