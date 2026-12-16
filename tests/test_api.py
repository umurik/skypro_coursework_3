from unittest.mock import Mock, patch

import pytest
import requests

from src.api import AeroplanesAPI


@pytest.fixture
def api() -> AeroplanesAPI:
    return AeroplanesAPI()


@patch("src.api.requests.get")
def test_connect_returns_json(mock_get, api):
    mock_get.return_value = Mock(status_code=200)
    mock_get.return_value.json.return_value = {"ok": True}

    result = api._connect("http://url", {})

    assert result == {"ok": True}
    assert mock_get.call_args.kwargs["timeout"] == 10


@patch("src.api.requests.get")
def test_connect_bad_status_returns_empty(mock_get, api):
    mock_get.return_value = Mock(status_code=403)

    result = api._connect("http://url", {})

    assert result == {}


@patch("src.api.requests.get")
def test_connect_raises_connection_error(mock_get, api):
    mock_get.side_effect = requests.exceptions.ConnectionError

    with pytest.raises(ConnectionError):
        api._connect("http://url", {})


@patch("src.api.requests.get")
def test_connect_broken_json_returns_empty(mock_get, api):
    mock_get.return_value = Mock(status_code=200)
    mock_get.return_value.json.side_effect = ValueError

    result = api._connect("http://url", {})

    assert result == {}


@patch("src.api.requests.get")
def test_get_bounding_box(mock_get, api):
    mock_get.return_value = Mock(status_code=200)
    mock_get.return_value.json.return_value = [{"boundingbox": ["36.0", "43.7", "-9.3", "3.3"]}]

    box = api.get_bounding_box("Spain")

    assert box == [36.0, 43.7, -9.3, 3.3]


@patch("src.api.requests.get")
def test_get_bounding_box_not_found(mock_get, api):
    mock_get.return_value = Mock(status_code=200)
    mock_get.return_value.json.return_value = []

    with pytest.raises(ValueError):
        api.get_bounding_box("Neverland")


@patch("src.api.requests.get")
def test_get_bounding_box_broken_answer(mock_get, api):
    mock_get.return_value = Mock(status_code=200)
    mock_get.return_value.json.return_value = [{"bad": "answer"}]

    with pytest.raises(ValueError):
        api.get_bounding_box("Spain")


@patch("src.api.requests.get")
def test_get_aeroplanes_broken_answer(mock_get, api):
    box_answer = Mock(status_code=200)
    box_answer.json.return_value = [{"boundingbox": ["36.0", "43.7", "-9.3", "3.3"]}]
    states_answer = Mock(status_code=200)
    states_answer.json.return_value = ["bad", "answer"]
    mock_get.side_effect = [box_answer, states_answer]

    result = api.get_aeroplanes("Spain")

    assert result == []
    assert api.aeroplanes == []


@patch("src.api.requests.get")
def test_get_aeroplanes(mock_get, api):
    # first call - nominatim bounding box, second - opensky states
    box_answer = Mock(status_code=200)
    box_answer.json.return_value = [{"boundingbox": ["36.0", "43.7", "-9.3", "3.3"]}]
    states_answer = Mock(status_code=200)
    states_answer.json.return_value = {"time": 1, "states": [["a", "b", "Spain"]]}
    mock_get.side_effect = [box_answer, states_answer]

    result = api.get_aeroplanes("Spain")

    assert result == [["a", "b", "Spain"]]
    assert api.aeroplanes == [["a", "b", "Spain"]]


@patch("src.api.requests.get")
def test_get_aeroplanes_empty_states(mock_get, api):
    box_answer = Mock(status_code=200)
    box_answer.json.return_value = [{"boundingbox": ["36.0", "43.7", "-9.3", "3.3"]}]
    states_answer = Mock(status_code=200)
    states_answer.json.return_value = {"time": 1, "states": None}
    mock_get.side_effect = [box_answer, states_answer]

    result = api.get_aeroplanes("Spain")

    assert result == []
