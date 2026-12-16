import pytest

from src.aeroplane import Aeroplane


@pytest.fixture
def aeroplane() -> Aeroplane:
    return Aeroplane("abc123", "UAL1621", "United States", 268.79, 10203.18)


def test_init_sets_attributes(aeroplane):
    assert aeroplane.icao24 == "abc123"
    assert aeroplane.callsign == "UAL1621"
    assert aeroplane.origin_country == "United States"
    assert aeroplane.velocity == 268.79
    assert aeroplane.altitude == 10203.18
    assert aeroplane.on_ground is False


def test_callsign_is_stripped():
    aeroplane = Aeroplane("abc123", "AFR39GH ", "France", 100.0, 5000.0)

    assert aeroplane.callsign == "AFR39GH"


def test_empty_callsign_becomes_unknown():
    aeroplane = Aeroplane("abc123", "   ", "France", 100.0, 5000.0)

    assert aeroplane.callsign == "unknown"


def test_empty_country_raises():
    with pytest.raises(ValueError):
        Aeroplane("abc123", "UAL1621", "", 100.0, 5000.0)


def test_negative_velocity_raises():
    with pytest.raises(ValueError):
        Aeroplane("abc123", "UAL1621", "United States", -5.0, 5000.0)


def test_none_velocity_becomes_zero():
    aeroplane = Aeroplane("abc123", "UAL1621", "United States", None, 5000.0)

    assert aeroplane.velocity == 0.0


def test_none_altitude_becomes_zero():
    aeroplane = Aeroplane("abc123", "UAL1621", "United States", 100.0, None)

    assert aeroplane.altitude == 0.0


def test_bad_altitude_type_raises():
    with pytest.raises(ValueError):
        Aeroplane("abc123", "UAL1621", "United States", 100.0, "high")


def test_compare_by_speed_less():
    slow = Aeroplane("abc123", "A", "Spain", 100.0, 9000.0)
    fast = Aeroplane("abc123", "B", "Spain", 300.0, 1000.0)

    assert slow < fast
    assert fast > slow
    assert slow <= fast
    assert fast >= slow


def test_compare_equal_speed():
    one = Aeroplane("abc123", "A", "Spain", 200.0, 9000.0)
    two = Aeroplane("abc123", "B", "France", 200.0, 1000.0)

    assert one == two


def test_compare_by_altitude_via_property():
    low = Aeroplane("abc123", "A", "Spain", 100.0, 1000.0)
    high = Aeroplane("abc123", "B", "Spain", 100.0, 9000.0)

    assert low.altitude < high.altitude


def test_compare_by_speed_method():
    slow = Aeroplane("abc123", "A", "Spain", 100.0, 9000.0)
    fast = Aeroplane("abc123", "B", "Spain", 300.0, 1000.0)

    assert slow.compare_by_speed(fast) == -1
    assert fast.compare_by_speed(slow) == 1
    assert slow.compare_by_speed(slow) == 0


def test_compare_by_altitude_method():
    low = Aeroplane("abc123", "A", "Spain", 100.0, 1000.0)
    high = Aeroplane("abc123", "B", "Spain", 100.0, 9000.0)

    assert low.compare_by_altitude(high) == -1
    assert high.compare_by_altitude(low) == 1
    assert low.compare_by_altitude(low) == 0


def test_compare_methods_with_other_type():
    aeroplane = Aeroplane("abc123", "A", "Spain", 100.0, 1000.0)

    with pytest.raises(TypeError):
        aeroplane.compare_by_speed("not an aeroplane")
    with pytest.raises(TypeError):
        aeroplane.compare_by_altitude("not an aeroplane")


def test_compare_with_other_type():
    aeroplane = Aeroplane("abc123", "A", "Spain", 100.0, 1000.0)

    assert (aeroplane == "not an aeroplane") is False


def test_to_dict(aeroplane):
    result = aeroplane.to_dict()

    assert result == {
        "icao24": "abc123",
        "callsign": "UAL1621",
        "origin_country": "United States",
        "velocity": 268.79,
        "altitude": 10203.18,
        "on_ground": False,
    }


def test_str_contains_callsign(aeroplane):
    assert "UAL1621" in str(aeroplane)


def test_cast_to_object_list():
    states = [
        [
            "abc123",
            "UAL1621 ",
            "United States",
            1,
            1,
            5.5,
            49.6,
            9639.3,
            False,
            268.79,
            227.11,
            0.0,
            None,
            10203.18,
            "1350",
            False,
            0,
        ],
        [
            "def456",
            "AFR39GH ",
            "France",
            1,
            1,
            8.5,
            49.6,
            9639.3,
            True,
            91.44,
            227.11,
            0.0,
            None,
            9547.86,
            "1350",
            False,
            0,
        ],
    ]

    aeroplanes = Aeroplane.cast_to_object_list(states)

    assert len(aeroplanes) == 2
    assert aeroplanes[0].callsign == "UAL1621"
    assert aeroplanes[1].on_ground is True


def test_cast_skips_broken_records():
    states = [
        [
            "abc123",
            "UAL1621 ",
            "United States",
            1,
            1,
            5.5,
            49.6,
            9639.3,
            False,
            268.79,
            227.11,
            0.0,
            None,
            10203.18,
            "1350",
            False,
            0,
        ],
        ["broken", "SHORT"],  # not enough fields
    ]

    aeroplanes = Aeroplane.cast_to_object_list(states)

    assert len(aeroplanes) == 1


def test_empty_icao24_raises():
    with pytest.raises(ValueError):
        Aeroplane("", "UAL1621", "United States", 100.0, 5000.0)


def test_icao24_is_lowercased():
    aeroplane = Aeroplane(" ABC123 ", "UAL1621", "United States", 100.0, 5000.0)

    assert aeroplane.icao24 == "abc123"
