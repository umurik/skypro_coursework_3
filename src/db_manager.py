from abc import ABC, abstractmethod
from typing import Any

import psycopg2
from psycopg2.extras import RealDictCursor

from src.config import DBConfig

AEROPLANE_FIELDS = """
    a.icao24,
    a.callsign,
    a.origin_country,
    c.name AS airspace_country,
    a.velocity,
    a.altitude,
    a.on_ground
"""


class AbstractDBManager(ABC):
    """Abstract class for reading saved aeroplanes from the database."""

    @abstractmethod
    def get_countries_and_aeroplanes_count(self) -> list[dict]:
        """Function for getting countries and the number of aeroplanes in their airspace."""

    @abstractmethod
    def get_all_aeroplanes(self) -> list[dict]:
        """Function for getting all aeroplanes."""

    @abstractmethod
    def get_avg_speed(self) -> float:
        """Function for getting the average speed of all aeroplanes."""

    @abstractmethod
    def get_aeroplanes_with_higher_speed(self) -> list[dict]:
        """Function for getting aeroplanes with speed higher than the average."""

    @abstractmethod
    def get_aeroplanes_with_keyword(self, keyword: str) -> list[dict]:
        """Function for getting aeroplanes whose callsign contains the keyword."""


class DBManager(AbstractDBManager):
    """Class for reading countries and aeroplanes from PostgreSQL."""

    def __init__(self, config: DBConfig) -> None:
        self.config = config

    def _fetchall(self, query: str, params: tuple[Any, ...] = ()) -> list[dict]:
        """Function for executing a query and returning all rows as dictionaries.

        Args:
            query: SQL query with %s placeholders.
            params: Query parameters.

        Returns:
            List of rows as dictionaries.
        """
        connection = psycopg2.connect(**self.config.connect_kwargs())
        try:
            with connection.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(query, params)
                rows = [dict(row) for row in cursor.fetchall()]
        finally:
            connection.close()
        return rows

    def get_countries_and_aeroplanes_count(self) -> list[dict]:
        """Function for getting countries and the number of aeroplanes in their airspace."""
        query = """
            SELECT c.name, COUNT(a.id) AS aeroplanes_count
            FROM countries c
            LEFT JOIN aeroplanes a ON a.country_id = c.id
            GROUP BY c.id, c.name
            ORDER BY aeroplanes_count DESC, c.name
        """
        return self._fetchall(query)

    def get_all_aeroplanes(self) -> list[dict]:
        """Function for getting all aeroplanes with the country of their airspace."""
        query = f"""
            SELECT {AEROPLANE_FIELDS}
            FROM aeroplanes a
            JOIN countries c ON c.id = a.country_id
            ORDER BY c.name, a.callsign
        """
        return self._fetchall(query)

    def get_avg_speed(self) -> float:
        """Function for getting the average speed of all aeroplanes in m/s."""
        rows = self._fetchall("SELECT AVG(velocity) AS avg_speed FROM aeroplanes")
        value = rows[0]["avg_speed"] if rows else None
        return float(value) if value is not None else 0.0

    def get_aeroplanes_with_higher_speed(self) -> list[dict]:
        """Function for getting aeroplanes with speed higher than the average."""
        query = f"""
            SELECT {AEROPLANE_FIELDS}
            FROM aeroplanes a
            JOIN countries c ON c.id = a.country_id
            WHERE a.velocity > (SELECT AVG(velocity) FROM aeroplanes)
            ORDER BY a.velocity DESC
        """
        return self._fetchall(query)

    def get_aeroplanes_with_keyword(self, keyword: str) -> list[dict]:
        """Function for getting aeroplanes whose callsign contains the keyword.

        Args:
            keyword: Substring to search in callsigns, case insensitive.

        Returns:
            List of matching aeroplanes.
        """
        escaped = keyword.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        query = f"""
            SELECT {AEROPLANE_FIELDS}
            FROM aeroplanes a
            JOIN countries c ON c.id = a.country_id
            WHERE a.callsign ILIKE %s
            ORDER BY a.callsign
        """
        return self._fetchall(query, (f"%{escaped}%",))
