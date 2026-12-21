from unittest.mock import Mock, call, patch

from pytest import raises
from requests.exceptions import ChunkedEncodingError

from faapi.base import FAAPI


def test_get_200_without_retries():
    with patch("faapi.base.get_robots"):
        api = FAAPI([{"name": "a", "value": "test"}])

    api.max_retries = 2

    with patch("faapi.base.get") as mock_get, \
            patch("faapi.base.sleep") as mock_sleep, \
            patch.object(api, "handle_delay"):
        mock_get.return_value = Mock(status_code=200)

        response = api.get("/")

        assert response.status_code == 200
        mock_get.assert_called_once()
        mock_sleep.assert_not_called()


def test_retry_on_520():
    with patch("faapi.base.get_robots"):
        api = FAAPI([{"name": "a", "value": "test"}])

    api.max_retries = 2

    with patch("faapi.base.get") as mock_get, \
            patch("faapi.base.sleep") as mock_sleep, \
            patch.object(api, "handle_delay"):

        mock_get.side_effect = [
            Mock(status_code=520),
            Mock(status_code=200),
        ]

        response = api.get("/")

        assert response.status_code == 200
        assert mock_get.call_count == 2
        mock_sleep.assert_called_once_with(2)

def test_retry_on_520_3times():
    with patch("faapi.base.get_robots"):
        api = FAAPI([{"name": "a", "value": "test"}])

    api.max_retries = 2

    with patch("faapi.base.get") as mock_get, \
            patch("faapi.base.sleep") as mock_sleep, \
            patch.object(api, "handle_delay"):

        mock_get.side_effect = [
            Mock(status_code=520),
            Mock(status_code=520),
            Mock(status_code=520),
        ]

        response = api.get("/")

        assert response.status_code == 520
        assert mock_get.call_count == 3
        assert mock_sleep.call_args_list == [call(2), call(4)]


def test_retry_on_chunked_encoding_error():
    with patch("faapi.base.get_robots"):
        api = FAAPI([{"name": "a", "value": "test"}])

    api.max_retries = 2

    with patch("faapi.base.get") as mock_get, \
            patch("faapi.base.sleep") as mock_sleep, \
            patch.object(api, "handle_delay"):
        mock_get.side_effect = [ChunkedEncodingError(), Mock(status_code=200)]

        response = api.get("/")

        assert response.status_code == 200
        assert mock_get.call_count == 2
        mock_sleep.assert_called_once_with(2)


def test_get_403_without_retries():
    with patch("faapi.base.get_robots"):
        api = FAAPI([{"name": "a", "value": "test"}])

    api.max_retries = 2

    with patch("faapi.base.get") as mock_get, \
            patch("faapi.base.sleep") as mock_sleep, \
            patch.object(api, "handle_delay"):
        mock_get.return_value = Mock(status_code=403)

        response = api.get("/")

        assert response.status_code == 403
        mock_get.assert_called_once()
        mock_sleep.assert_not_called()


def test_zero_max_retries_returns_first_520():
    with patch("faapi.base.get_robots"):
        api = FAAPI([{"name": "a", "value": "test"}])

    api.max_retries = 0

    with patch("faapi.base.get") as mock_get, \
            patch("faapi.base.sleep") as mock_sleep, \
            patch.object(api, "handle_delay"):
        mock_get.return_value = Mock(status_code=520)

        response = api.get("/")

        assert response.status_code == 520
        mock_get.assert_called_once()
        mock_sleep.assert_not_called()


def test_negative_max_retries_raises_value_error():
    with patch("faapi.base.get_robots"):
        api = FAAPI([{"name": "a", "value": "test"}])

    api.max_retries = -1

    with patch("faapi.base.get") as mock_get, \
            patch("faapi.base.sleep") as mock_sleep, \
            patch.object(api, "handle_delay"):
        with raises(ValueError, match="max_retries"):
            api.get("/")

        mock_get.assert_not_called()
        mock_sleep.assert_not_called()
