from unittest.mock import MagicMock, patch

from src.aeroplane import Aeroplane
from src.config import DBConfig
from src.db_loader import DBLoader


def _config() -> DBConfig:
    return DBConfig("localhost", 5432, "aeroplanes", "user", "pass", "postgres", "")


@patch("src.db_loader.psycopg2.connect")
def test_load_countries_upserts_and_returns_ids(mock_connect):
    connection = MagicMock()
    cursor = MagicMock()
    cursor.fetchall.return_value = [(1, "Germany"), (2, "Spain")]
    connection.cursor.return_value.__enter__.return_value = cursor
    mock_connect.return_value = connection

    ids = DBLoader(_config()).load_countries({"Germany": [47.0, 55.0, 5.0, 15.0], "Spain": [36.0, 43.7, -9.3, 3.3]})

    assert ids == {"Germany": 1, "Spain": 2}
    assert cursor.execute.call_count == 3
    connection.close.assert_called_once()


@patch("src.db_loader.psycopg2.connect")
def test_load_aeroplanes_replaces_country_items(mock_connect):
    connection = MagicMock()
    cursor = MagicMock()
    connection.cursor.return_value.__enter__.return_value = cursor
    mock_connect.return_value = connection
    aeroplanes = [Aeroplane("abc123", "UAL1", "United States", 100.0, 5000.0, False)]

    DBLoader(_config()).load_aeroplanes(7, aeroplanes)

    assert cursor.execute.call_args.args[0].startswith("DELETE FROM aeroplanes")
    cursor.executemany.assert_called_once()
    params = cursor.executemany.call_args.args[1][0]
    assert params == ("abc123", "UAL1", "United States", 100.0, 5000.0, False, 7)
    connection.close.assert_called_once()


@patch("src.db_loader.psycopg2.connect")
def test_load_aeroplanes_empty_list_only_deletes(mock_connect):
    connection = MagicMock()
    cursor = MagicMock()
    connection.cursor.return_value.__enter__.return_value = cursor
    mock_connect.return_value = connection

    DBLoader(_config()).load_aeroplanes(7, [])

    cursor.execute.assert_called_once()
    cursor.executemany.assert_not_called()
