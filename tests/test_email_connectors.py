import sys
import unittest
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

from src.connectors.email.imap_connector import ImapConnector
from src.connectors.email.smtp_connector import SmtpConnector


class TestEmailConnectors(unittest.TestCase):
    @patch("src.connectors.email.imap_connector.IMAPClient")
    def test_imap_connector_connects_and_logs_in(self, imap_client_cls):
        mail = MagicMock()
        imap_client_cls.return_value = mail

        connector = ImapConnector("imap.example.com", "user", "pass")
        result = connector.connect()

        imap_client_cls.assert_called_once_with("imap.example.com", ssl=True)
        mail.login.assert_called_once_with("user", "pass")
        self.assertIs(result, mail)

    @patch("src.connectors.email.smtp_connector.smtplib.SMTP")
    def test_smtp_connector_connects_and_logs_in(self, smtp_cls):
        server = MagicMock()
        smtp_cls.return_value = server

        connector = SmtpConnector("smtp.example.com", "user", "pass")
        result = connector.connect()

        smtp_cls.assert_called_once_with("smtp.example.com")
        server.login.assert_called_once_with("user", "pass")
        self.assertIs(result, server)


if __name__ == "__main__":
    unittest.main()
