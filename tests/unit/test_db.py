from sqlalchemy import inspect

from pharmcow.db import engine, init_db


def test_init_db_creates_tables() -> None:
    init_db()
    tables = set(inspect(engine).get_table_names())
    assert {"runs", "samples", "reports"} <= tables


def test_sqlite_foreign_keys_enabled() -> None:
    with engine.connect() as connection:
        value = connection.exec_driver_sql("PRAGMA foreign_keys").scalar()
    assert value == 1
