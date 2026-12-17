from unittest.mock import MagicMock, patch

from src.config import DBConfig
from src.db_creator import CREATE_AEROPLANES, CREATE_COUNTRIES, DBCreator


def _config() -> DBConfig:
    return DBConfig("localhost", 5432, "aeroplanes", "user", "pass", "postgres", "")


@patch("src.db_creator.psycopg2.connect")
def test_create_database_creates_when_missing(mock_connect):
    connection = MagicMock()
    cursor = MagicMock()
    cursor.fetchone.return_value = None
    connection.cursor.return_value.__enter__.return_value = cursor
    mock_connect.return_value = connection

    DBCreator(_config()).create_database()

    assert connection.autocommit is True
    assert cursor.execute.call_count == 2
    connection.close.assert_called_once()
    mock_connect.assert_called_once_with(host="localhost", port=5432, dbname="postgres", user="postgres", password="")


@patch("src.db_creator.psycopg2.connect")
def test_create_database_skips_existing(mock_connect):
    connection = MagicMock()
    cursor = MagicMock()
    cursor.fetchone.return_value = (1,)
    connection.cursor.return_value.__enter__.return_value = cursor
    mock_connect.return_value = connection

    DBCreator(_config()).create_database()

    assert cursor.execute.call_count == 1
    connection.close.assert_called_once()


@patch("src.db_creator.psycopg2.connect")
def test_create_tables_executes_both_queries(mock_connect):
    connection = MagicMock()
    cursor = MagicMock()
    connection.cursor.return_value.__enter__.return_value = cursor
    mock_connect.return_value = connection

    DBCreator(_config()).create_tables()

    queries = [call.args[0] for call in cursor.execute.call_args_list]
    assert queries == [CREATE_COUNTRIES, CREATE_AEROPLANES]
    connection.close.assert_called_once()
