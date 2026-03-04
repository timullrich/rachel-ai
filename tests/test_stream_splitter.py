import sys
import unittest
from unittest.mock import MagicMock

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

from src.connectors.openai.stream_splitter import StreamSplitter


class TestStreamSplitter(unittest.TestCase):
    def test_multiple_consumers_receive_all_chunks(self):
        stream = iter(["a", "b", "c"])
        splitter = StreamSplitter(stream)

        splitter.start()

        consumer_one = list(splitter.get())
        consumer_two = list(splitter.get())

        self.assertEqual(["a", "b", "c"], consumer_one)
        self.assertEqual(["a", "b", "c"], consumer_two)
        self.assertTrue(splitter.finished)


if __name__ == "__main__":
    unittest.main()
