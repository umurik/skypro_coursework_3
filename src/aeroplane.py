class Aeroplane:
    """Class for one aeroplane from opensky-network."""

    ICAO24 = 0
    CALLSIGN = 1
    ORIGIN_COUNTRY = 2
    ON_GROUND = 8
    VELOCITY = 9
    GEO_ALTITUDE = 13

    __icao24: str
    __callsign: str
    __origin_country: str
    __velocity: float
    __altitude: float
    __on_ground: bool

    def __init__(
        self,
        icao24: str,
        callsign: str,
        origin_country: str,
        velocity: float,
        altitude: float,
        on_ground: bool = False,
    ) -> None:
        """Function for initializing the aeroplane with validation.

        Args:
            icao24: Unique transponder address of the aeroplane.
            callsign: Call sign of the aeroplane.
            origin_country: Country of registration.
            velocity: Speed in m/s.
            altitude: Altitude in meters.
            on_ground: True if the aeroplane is on the ground.
        """
        self.icao24 = icao24
        self.callsign = callsign
        self.origin_country = origin_country
        self.velocity = velocity
        self.altitude = altitude
        self.__on_ground = bool(on_ground)

    @property
    def icao24(self) -> str:
        return self.__icao24

    @icao24.setter
    def icao24(self, value: str) -> None:
        if not isinstance(value, str) or value.strip() == "":
            raise ValueError("ICAO24 can not be empty")
        self.__icao24 = value.strip().lower()

    @property
    def callsign(self) -> str:
        return self.__callsign

    @callsign.setter
    def callsign(self, value: str) -> None:
        if not isinstance(value, str) or value.strip() == "":
            self.__callsign = "unknown"
        else:
            self.__callsign = value.strip()

    @property
    def origin_country(self) -> str:
        return self.__origin_country

    @origin_country.setter
    def origin_country(self, value: str) -> None:
        if not isinstance(value, str) or value.strip() == "":
            raise ValueError("Origin country can not be empty")
        self.__origin_country = value.strip()

    @property
    def velocity(self) -> float:
        return self.__velocity

    @velocity.setter
    def velocity(self, value: float) -> None:
        if value is None:
            self.__velocity = 0.0
            return
        if not isinstance(value, (int, float)) or value < 0:
            raise ValueError("Velocity must be a positive number")
        self.__velocity = float(value)

    @property
    def altitude(self) -> float:
        return self.__altitude

    @altitude.setter
    def altitude(self, value: float) -> None:
        if value is None:
            self.__altitude = 0.0
            return
        if not isinstance(value, (int, float)):
            raise ValueError("Altitude must be a number")
        self.__altitude = float(value)

    @property
    def on_ground(self) -> bool:
        return self.__on_ground

    def __str__(self) -> str:
        place = "on the ground" if self.__on_ground else "in the air"
        return (
            f"{self.__icao24} {self.__callsign} ({self.__origin_country}), "
            f"speed {self.__velocity} m/s, altitude {self.__altitude} m, {place}"
        )

    def __repr__(self) -> str:
        return (
            f"Aeroplane('{self.__icao24}', '{self.__callsign}', '{self.__origin_country}', "
            f"{self.__velocity}, {self.__altitude})"
        )

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Aeroplane):
            return NotImplemented
        return self.__velocity == other.velocity

    def __lt__(self, other: "Aeroplane") -> bool:
        if not isinstance(other, Aeroplane):
            return NotImplemented
        return self.__velocity < other.velocity

    def __le__(self, other: "Aeroplane") -> bool:
        if not isinstance(other, Aeroplane):
            return NotImplemented
        return self.__velocity <= other.velocity

    def __gt__(self, other: "Aeroplane") -> bool:
        if not isinstance(other, Aeroplane):
            return NotImplemented
        return self.__velocity > other.velocity

    def __ge__(self, other: "Aeroplane") -> bool:
        if not isinstance(other, Aeroplane):
            return NotImplemented
        return self.__velocity >= other.velocity

    def compare_by_speed(self, other: "Aeroplane") -> int:
        """Function for comparing aeroplanes by speed.

        Args:
            other: Aeroplane to compare with.

        Returns:
            -1, 0 or 1.

        Raises:
            TypeError: If other is not an Aeroplane.
        """
        if not isinstance(other, Aeroplane):
            raise TypeError("Can compare only with Aeroplane")
        if self.__velocity < other.velocity:
            return -1
        if self.__velocity > other.velocity:
            return 1
        return 0

    def compare_by_altitude(self, other: "Aeroplane") -> int:
        """Function for comparing aeroplanes by altitude.

        Args:
            other: Aeroplane to compare with.

        Returns:
            -1, 0 or 1.

        Raises:
            TypeError: If other is not an Aeroplane.
        """
        if not isinstance(other, Aeroplane):
            raise TypeError("Can compare only with Aeroplane")
        if self.__altitude < other.altitude:
            return -1
        if self.__altitude > other.altitude:
            return 1
        return 0

    def to_dict(self) -> dict:
        """Function for turning aeroplane into a dictionary."""
        return {
            "icao24": self.__icao24,
            "callsign": self.__callsign,
            "origin_country": self.__origin_country,
            "velocity": self.__velocity,
            "altitude": self.__altitude,
            "on_ground": self.__on_ground,
        }

    @classmethod
    def cast_to_object_list(cls, raw_aeroplanes: list) -> list["Aeroplane"]:
        """Function for converting opensky state vectors into Aeroplane objects.

        Args:
            raw_aeroplanes: List of state vectors from opensky-network.

        Returns:
            List of Aeroplane objects, broken records are skipped.
        """
        aeroplanes = []
        for state in raw_aeroplanes:
            try:
                aeroplane = cls(
                    icao24=state[cls.ICAO24],
                    callsign=state[cls.CALLSIGN],
                    origin_country=state[cls.ORIGIN_COUNTRY],
                    velocity=state[cls.VELOCITY],
                    altitude=state[cls.GEO_ALTITUDE],
                    on_ground=state[cls.ON_GROUND],
                )
            except ValueError, IndexError, TypeError:
                continue
            aeroplanes.append(aeroplane)
        return aeroplanes
