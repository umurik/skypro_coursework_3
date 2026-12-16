from abc import ABC, abstractmethod

import requests


class AbstractAPI(ABC):
    """Abstract class for services that talk to an external HTTP API."""

    @abstractmethod
    def _connect(self, url: str, params: dict, timeout: int = 10) -> dict | list:
        """Function for sending a request and returning the parsed answer."""
        pass

    @abstractmethod
    def get_bounding_box(self, country: str) -> list:
        """Function for getting geographic coordinates of a country."""
        pass

    @abstractmethod
    def get_aeroplanes(self, country: str) -> list:
        """Function for getting aeroplanes in the country airspace."""
        pass


class AeroplanesAPI(AbstractAPI):
    """Class for working with nominatim and opensky APIs."""

    def __init__(self) -> None:
        self.__nominatim_url = "https://nominatim.openstreetmap.org/search"
        self.__opensky_url = "https://opensky-network.org/api/states/all"
        self.__headers = {"User-Agent": "coursework-2 aeroplanes app"}
        self.aeroplanes: list = []
        self.bounding_box: list[float] = []

    def _connect(self, url: str, params: dict, timeout: int = 10) -> dict | list:
        """Function for sending GET request and returning parsed JSON.

        Args:
            url: API address.
            params: Query parameters.
            timeout: Request timeout in seconds.

        Returns:
            Parsed JSON or empty dict on error.

        Raises:
            ConnectionError: If the request failed.
        """
        try:
            responce = requests.get(url, params=params, headers=self.__headers, timeout=timeout)
        except requests.exceptions.RequestException:
            raise ConnectionError("Can not connect to the API")
        if responce.status_code != 200:
            return {}
        try:
            data: dict | list = responce.json()
            return data
        except ValueError:
            return {}

    def get_bounding_box(self, country: str) -> list:
        """Function for getting bounding box of a country from nominatim.

        Args:
            country: Country name.

        Returns:
            List of four coordinates [south, north, west, east].

        Raises:
            ValueError: If the country was not found or answer is broken.
        """
        params = {"q": country, "format": "json", "featuretype": "country"}
        raw = self._connect(self.__nominatim_url, params)
        if not isinstance(raw, list) or not raw:
            raise ValueError(f"Country {country} not found")
        # nominatim returns the strings, we cast them to float ourselves
        try:
            box = raw[0]["boundingbox"]
            if not isinstance(box, list) or len(box) != 4:
                raise ValueError
            self.bounding_box = [float(coord) for coord in box]
            return self.bounding_box
        except KeyError, IndexError, TypeError, ValueError:
            raise ValueError(f"Can not get coordinates for country {country}")

    def get_aeroplanes(self, country: str) -> list:
        """Function for getting aeroplanes in the airspace of a country.

        Args:
            country: Country name.

        Returns:
            List of state vectors from opensky.
        """
        south, north, west, east = self.get_bounding_box(country)
        params = {
            "lamin": south,
            "lomin": west,
            "lamax": north,
            "lomax": east,
        }
        raw = self._connect(self.__opensky_url, params)
        # opensky puts the state vectors under the "states" key, it can be
        # none when nobody is flying in the box at the moment
        if not isinstance(raw, dict):
            self.aeroplanes = []
            return self.aeroplanes
        states = raw.get("states")
        self.aeroplanes = states if isinstance(states, list) else []
        return self.aeroplanes
