import sys
import unittest
from datetime import datetime
from types import SimpleNamespace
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

from src.exceptions import EmailDeletionError, EmailNotFound
from src.services.email_service import EmailService


class TestEmailService(unittest.TestCase):
    def setUp(self):
        self.smtp_connector = MagicMock()
        self.imap_connector = MagicMock()
        self.smtp_connector.smtp_user = "sender@example.com"
        self.service = EmailService(self.smtp_connector, self.imap_connector)

    def test_send_email_success(self):
        server = MagicMock()
        self.smtp_connector.connect.return_value.__enter__.return_value = server

        result = self.service.send("to@example.com", "Subject", "Body")

        self.assertIn("Email successfully sent to to@example.com", result)
        server.send_message.assert_called_once()
        message = server.send_message.call_args[0][0]
        self.assertEqual("Subject", message["Subject"])
        self.assertEqual("sender@example.com", message["From"])
        self.assertEqual("to@example.com", message["To"])

    def test_get_email_not_found_raises(self):
        mail = MagicMock()
        self.imap_connector.connect.return_value.__enter__.return_value = mail
        mail.fetch.return_value = {}

        with self.assertRaises(EmailNotFound):
            self.service.get("123")

        mail.select_folder.assert_called_once_with("INBOX")

    def test_list_builds_filters_and_orders_results(self):
        mail = MagicMock()
        self.imap_connector.connect.return_value.__enter__.return_value = mail
        mail.search.return_value = [1, 2, 3]

        envelopes = {
            1: SimpleNamespace(
                subject=b"Subject 1",
                from_=["Sender 1 <s1@example.com>"],
                date=datetime(2024, 1, 1, 12, 0, 0),
            ),
            2: SimpleNamespace(
                subject=b"Subject 2",
                from_=["Sender 2 <s2@example.com>"],
                date=datetime(2024, 1, 2, 12, 0, 0),
            ),
            3: SimpleNamespace(
                subject=b"Subject 3",
                from_=["Sender 3 <s3@example.com>"],
                date=datetime(2024, 1, 3, 12, 0, 0),
            ),
        }

        def fetch_side_effect(email_ids, _fields):
            email_id = email_ids[0]
            return {email_id: {b"ENVELOPE": envelopes[email_id]}}

        mail.fetch.side_effect = fetch_side_effect

        date_from = datetime(2024, 1, 1)
        date_to = datetime(2024, 1, 31)

        results = self.service.list(
            count=3,
            from_filter="alerts@example.com",
            subject_filter="Report",
            unread_only=True,
            date_from=date_from,
            date_to=date_to,
        )

        mail.search.assert_called_once_with(
            [
                "ALL",
                "UNSEEN",
                "FROM",
                "alerts@example.com",
                "SUBJECT",
                "Report",
                "SINCE",
                "01-Jan-2024",
                "BEFORE",
                "31-Jan-2024",
            ]
        )

        self.assertEqual(3, len(results))
        self.assertEqual("3", results[0]["email_id"])
        self.assertEqual("Subject 3", results[0]["subject"])

    def test_delete_raises_on_failed_mark(self):
        mail = MagicMock()
        self.imap_connector.connect.return_value.__enter__.return_value = mail
        mail.add_flags.return_value = None

        with self.assertRaises(EmailDeletionError):
            self.service.delete(["1", "2"])


if __name__ == "__main__":
    unittest.main()
