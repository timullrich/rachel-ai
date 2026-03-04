import sys
import unittest
from datetime import datetime
from unittest.mock import MagicMock, patch

sys.modules.setdefault("pycoingecko", MagicMock())
sys.modules.setdefault("pyowm", MagicMock())
sys.modules.setdefault("spotipy", MagicMock())
sys.modules.setdefault("spotipy.oauth2", MagicMock())
sys.modules.setdefault("imapclient", MagicMock())
sys.modules.setdefault("openai", MagicMock())
sys.modules.setdefault("openai._streaming", MagicMock())
sys.modules.setdefault("openai.types", MagicMock())
sys.modules.setdefault("openai.types.chat", MagicMock())
sys.modules.setdefault("openai.types.chat.chat_completion_chunk", MagicMock())

from src.services.weather_service import WeatherService


class FixedDatetime(datetime):
    @classmethod
    def utcnow(cls):
        return cls(2024, 1, 1, 0, 0, 0)


class TestWeatherService(unittest.TestCase):
    def test_is_within_days_respects_cutoff(self):
        connector = MagicMock()
        service = WeatherService(connector)

        with patch("src.services.weather_service.datetime", FixedDatetime):
            self.assertTrue(
                service._is_within_days("2024-01-02T00:00:00Z", 1)
            )
            self.assertFalse(
                service._is_within_days("2024-01-03T00:00:01Z", 1)
            )


if __name__ == "__main__":
    unittest.main()
