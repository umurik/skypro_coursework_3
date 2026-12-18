from typing import Any

import psycopg2

from src.aeroplane import Aeroplane
from src.config import DBConfig

UPSERT_COUNTRY = """
INSERT INTO countries (name, south, north, west, east)
VALUES (%s, %s, %s, %s, %s)
ON CONFLICT (name) DO UPDATE
SET south = EXCLUDED.south,
    north = EXCLUDED.north,
    west = EXCLUDED.west,
    east = EXCLUDED.east
"""

INSERT_AEROPLANE = """
INSERT INTO aeroplanes (icao24, callsign, origin_country, velocity, altitude, on_ground, country_id)
VALUES (%s, %s, %s, %s, %s, %s, %s)
"""


class DBLoader:
    """Class for loading countries and aeroplanes into the database."""

    def __init__(self, config: DBConfig) -> None:
        self.config = config

    def load_countries(self, countries: dict[str, list[float]]) -> dict[str, int]:
        """Function for saving countries and returning their database ids.

        Args:
            countries: Mapping of country names to bounding boxes [south, north, west, east].

        Returns:
            Mapping of country names to their ids.
        """
        connection = psycopg2.connect(**self.config.connect_kwargs())
        try:
            with connection:
                with connection.cursor() as cursor:
                    for name, box in countries.items():
                        south, north, west, east = box
                        cursor.execute(UPSERT_COUNTRY, (name, south, north, west, east))
                    cursor.execute(
                        "SELECT id, name FROM countries WHERE name = ANY(%s)",
                        (list(countries),),
                    )
                    rows: list[tuple[Any, Any]] = cursor.fetchall()
        finally:
            connection.close()
        return {str(name): int(country_id) for country_id, name in rows}

    def load_aeroplanes(self, country_id: int, aeroplanes: list[Aeroplane]) -> None:
        """Function for replacing aeroplanes of one country with the new list.

        Args:
            country_id: Database id of the country whose airspace was scanned.
            aeroplanes: Aeroplanes found in the airspace.
        """
        records = [
            (
                aeroplane.icao24,
                aeroplane.callsign,
                aeroplane.origin_country,
                aeroplane.velocity,
                aeroplane.altitude,
                aeroplane.on_ground,
                country_id,
            )
            for aeroplane in aeroplanes
        ]
        connection = psycopg2.connect(**self.config.connect_kwargs())
        try:
            with connection:
                with connection.cursor() as cursor:
                    cursor.execute("DELETE FROM aeroplanes WHERE country_id = %s", (country_id,))
                    if records:
                        cursor.executemany(INSERT_AEROPLANE, records)
        finally:
            connection.close()
