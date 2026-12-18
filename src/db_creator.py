import psycopg2
from psycopg2 import sql

from src.config import DBConfig

CREATE_COUNTRIES = """
CREATE TABLE IF NOT EXISTS countries (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    south DOUBLE PRECISION NOT NULL,
    north DOUBLE PRECISION NOT NULL,
    west DOUBLE PRECISION NOT NULL,
    east DOUBLE PRECISION NOT NULL
)
"""

CREATE_AEROPLANES = """
CREATE TABLE IF NOT EXISTS aeroplanes (
    id SERIAL PRIMARY KEY,
    icao24 VARCHAR(10) NOT NULL,
    callsign VARCHAR(20) NOT NULL,
    origin_country VARCHAR(100) NOT NULL,
    velocity DOUBLE PRECISION NOT NULL DEFAULT 0,
    altitude DOUBLE PRECISION NOT NULL DEFAULT 0,
    on_ground BOOLEAN NOT NULL DEFAULT FALSE,
    country_id INTEGER NOT NULL REFERENCES countries (id) ON DELETE CASCADE
)
"""


class DBCreator:
    """Class for creating the PostgreSQL database and its tables."""

    def __init__(self, config: DBConfig) -> None:
        self.config = config

    def create_database(self) -> None:
        """Function for creating the application database if it does not exist."""
        connection = psycopg2.connect(**self.config.admin_connect_kwargs())
        connection.autocommit = True
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1 FROM pg_database WHERE datname = %s", (self.config.name,))
                if cursor.fetchone() is None:
                    cursor.execute(
                        sql.SQL("CREATE DATABASE {} OWNER {}").format(
                            sql.Identifier(self.config.name), sql.Identifier(self.config.user)
                        )
                    )
        finally:
            connection.close()

    def create_tables(self) -> None:
        """Function for creating the countries and aeroplanes tables."""
        connection = psycopg2.connect(**self.config.connect_kwargs())
        try:
            with connection:
                with connection.cursor() as cursor:
                    cursor.execute(CREATE_COUNTRIES)
                    cursor.execute(CREATE_AEROPLANES)
        finally:
            connection.close()
