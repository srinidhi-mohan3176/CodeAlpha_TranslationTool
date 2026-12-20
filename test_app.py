"""
test_app.py
-----------
Automated tests for the Flask API. Run with:  python test_app.py

The translation call is mocked for most tests, so they pass offline.
The last (optional) test does a real translation and is skipped
automatically if there is no internet connection.
"""

import unittest
from unittest.mock import patch

from app import app
from translator import TranslationError, translate_text


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_home_page_loads(self):
        res = self.client.get("/")
        self.assertEqual(res.status_code, 200)
        self.assertIn(b"LinguaSwift", res.data)

    def test_languages_endpoint(self):
        data = self.client.get("/api/languages").get_json()
        codes = [l["code"] for l in data["languages"]]
        self.assertIn("ta", codes)
        self.assertIn("en", codes)
        self.assertGreater(len(codes), 30)

    def test_empty_text_rejected(self):
        res = self.client.post("/api/translate", json={"text": "   ", "source": "auto", "target": "ta"})
        self.assertEqual(res.status_code, 400)
        self.assertIn("error", res.get_json())

    def test_invalid_json_rejected(self):
        res = self.client.post("/api/translate", data="not json", content_type="text/plain")
        self.assertEqual(res.status_code, 400)

    def test_too_long_text_rejected(self):
        res = self.client.post("/api/translate", json={"text": "a" * 6000, "source": "auto", "target": "ta"})
        self.assertEqual(res.status_code, 400)

    def test_unsupported_language_rejected(self):
        res = self.client.post("/api/translate", json={"text": "hi", "source": "auto", "target": "xx"})
        self.assertEqual(res.status_code, 400)

    @patch("translator.GoogleTranslator")
    def test_successful_translation(self, mock_cls):
        mock_cls.return_value.translate.return_value = "வணக்கம்"
        res = self.client.post("/api/translate", json={"text": "Hello", "source": "en", "target": "ta"})
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.get_json()["translation"], "வணக்கம்")

    @patch("translator.GoogleTranslator")
    def test_same_language_returns_input(self, mock_cls):
        res = self.client.post("/api/translate", json={"text": "Hello", "source": "en", "target": "en"})
        self.assertEqual(res.get_json()["translation"], "Hello")
        mock_cls.assert_not_called()

    @patch("translator.GoogleTranslator")
    def test_network_failure_gives_friendly_error(self, mock_cls):
        from deep_translator.exceptions import RequestError
        mock_cls.return_value.translate.side_effect = RequestError()
        res = self.client.post("/api/translate", json={"text": "Hello", "source": "en", "target": "ta"})
        self.assertEqual(res.status_code, 400)
        self.assertIn("internet", res.get_json()["error"])

    @patch("translator.GoogleTranslator")
    def test_rate_limit_gives_friendly_error(self, mock_cls):
        from deep_translator.exceptions import TooManyRequests
        mock_cls.return_value.translate.side_effect = TooManyRequests()
        with self.assertRaises(TranslationError):
            translate_text("Hello", "en", "ta")


class LiveTest(unittest.TestCase):
    def test_real_translation(self):
        try:
            result = translate_text("Hello, how are you?", "en", "fr")
        except TranslationError:
            self.skipTest("No internet / translation service unreachable")
        self.assertTrue(len(result) > 0)
        print("\nLive test: 'Hello, how are you?' ->", result)


if __name__ == "__main__":
    unittest.main(verbosity=2)
