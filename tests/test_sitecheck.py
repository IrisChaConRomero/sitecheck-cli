import json
import unittest
from unittest.mock import MagicMock, patch

from sitecheck.checker import CheckResult, check_url
from sitecheck.cli import format_table, main


class SiteCheckTests(unittest.TestCase):
    def test_invalid_url_returns_error(self):
        res = check_url("not-a-url")
        self.assertFalse(res.ok)
        self.assertIsNotNone(res.error)

    @patch("sitecheck.checker.check_ssl_days", return_value=45)
    @patch("sitecheck.checker.urlopen")
    def test_valid_https_url(self, mock_urlopen, _mock_ssl):
        mock_resp = MagicMock()
        mock_resp.getcode.return_value = 200
        mock_urlopen.return_value.__enter__.return_value = mock_resp

        res = check_url("https://example.com")
        self.assertTrue(res.ok)
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.ssl_days_remaining, 45)

    def test_format_table_and_json_cli(self):
        sample = [
            CheckResult(
                url="https://example.com",
                ok=True,
                status_code=200,
                latency_ms=42.5,
                ssl_days_remaining=60,
            )
        ]
        table = format_table(sample)
        self.assertIn("OK", table)
        self.assertIn("60d", table)

        with patch("sitecheck.cli.check_url", return_value=sample[0]):
            with patch("builtins.print") as mock_print:
                code = main(["https://example.com", "--json"])
                self.assertEqual(code, 0)
                payload = json.loads(mock_print.call_args[0][0])
                self.assertEqual(payload[0]["status_code"], 200)


if __name__ == "__main__":
    unittest.main()
