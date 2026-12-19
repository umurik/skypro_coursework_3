from unittest.mock import MagicMock, patch

from src.config import DBConfig
from src.db_manager import DBManager


def _config() -> DBConfig:
    return DBConfig("localhost", 5432, "aeroplanes", "user", "pass", "postgres", "")


def _manager_with_rows(rows):
    connection = MagicMock()
    cursor = MagicMock()
    cursor.fetchall.return_value = rows
    connection.cursor.return_value.__enter__.return_value = cursor
    patcher = patch("src.db_manager.psycopg2.connect", return_value=connection)
    patcher.start()
    manager = DBManager(_config())
    return manager, cursor, connection, patcher


def test_countries_query_uses_left_join():
    manager, cursor, connection, patcher = _manager_with_rows([{"name": "Spain", "aeroplanes_count": 2}])
    try:
        result = manager.get_countries_and_aeroplanes_count()
    finally:
        patcher.stop()

    query = cursor.execute.call_args.args[0]
    assert "LEFT JOIN aeroplanes" in query
    assert "COUNT(a.id)" in query
    assert result == [{"name": "Spain", "aeroplanes_count": 2}]
    connection.close.assert_called_once()


def test_all_aeroplanes_joins_countries():
    manager, cursor, _, patcher = _manager_with_rows([{"callsign": "ACA1"}])
    try:
        result = manager.get_all_aeroplanes()
    finally:
        patcher.stop()

    assert "JOIN countries" in cursor.execute.call_args.args[0]
    assert result == [{"callsign": "ACA1"}]


def test_avg_speed_returns_float():
    manager, cursor, _, patcher = _manager_with_rows([{"avg_speed": 150.5}])
    try:
        result = manager.get_avg_speed()
    finally:
        patcher.stop()

    assert result == 150.5
    assert isinstance(result, float)
    assert "AVG(velocity)" in cursor.execute.call_args.args[0]


def test_avg_speed_empty_table_returns_zero():
    manager, _, _, patcher = _manager_with_rows([{"avg_speed": None}])
    try:
        assert manager.get_avg_speed() == 0.0
    finally:
        patcher.stop()


def test_higher_speed_uses_avg_subquery():
    manager, cursor, _, patcher = _manager_with_rows([{"callsign": "FAST1"}])
    try:
        result = manager.get_aeroplanes_with_higher_speed()
    finally:
        patcher.stop()

    query = cursor.execute.call_args.args[0]
    assert "a.velocity > (SELECT AVG(velocity) FROM aeroplanes)" in query
    assert result == [{"callsign": "FAST1"}]


def test_keyword_search_escapes_wildcards():
    manager, cursor, _, patcher = _manager_with_rows([{"callsign": "ACA1"}])
    try:
        result = manager.get_aeroplanes_with_keyword("A_C%")
    finally:
        patcher.stop()

    query, params = cursor.execute.call_args.args
    assert "ILIKE %s" in query
    assert params == ("%A\\_C\\%%",)
    assert result == [{"callsign": "ACA1"}]


def test_keyword_search_escapes_backslash():
    manager, cursor, _, patcher = _manager_with_rows([])
    try:
        manager.get_aeroplanes_with_keyword("a\\b")
    finally:
        patcher.stop()

    assert cursor.execute.call_args.args[1] == ("%a\\\\b%",)
