import os
from dataclasses import dataclass
from typing import Any

from dotenv import load_dotenv


@dataclass
class DBConfig:
    """Class for storing PostgreSQL connection settings."""

    host: str
    port: int
    name: str
    user: str
    password: str
    admin_user: str
    admin_password: str

    @classmethod
    def from_env(cls, env_file: str = ".env") -> "DBConfig":
        """Function for loading database settings from an environment file.

        Args:
            env_file: Path to the .env file.

        Returns:
            Filled database configuration.
        """
        load_dotenv(env_file)
        return cls(
            host=os.getenv("DB_HOST", "localhost"),
            port=int(os.getenv("DB_PORT", "5432")),
            name=os.getenv("DB_NAME", "aeroplanes"),
            user=os.getenv("DB_USER", "aeroplanes_user"),
            password=os.getenv("DB_PASSWORD", ""),
            admin_user=os.getenv("DB_ADMIN_USER", "postgres"),
            admin_password=os.getenv("DB_ADMIN_PASSWORD", ""),
        )

    def connect_kwargs(self) -> dict[str, Any]:
        """Function for returning psycopg2 connection kwargs for the application database."""
        return {
            "host": self.host,
            "port": self.port,
            "dbname": self.name,
            "user": self.user,
            "password": self.password,
        }

    def admin_connect_kwargs(self) -> dict[str, Any]:
        """Function for returning psycopg2 connection kwargs for the maintenance database."""
        return {
            "host": self.host,
            "port": self.port,
            "dbname": "postgres",
            "user": self.admin_user,
            "password": self.admin_password,
        }
