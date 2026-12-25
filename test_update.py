# SPDX-License-Identifier: GPL-3.0-only
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from update import convert, download, normalize, verify_license, write_atomic


class ConversionTests(unittest.TestCase):
    def test_normalize(self):
        self.assertEqual(normalize("Example.COM."), "example.com")
        for bad in ["*.example.com", ".example.com", "127.0.0.1",
                    "https://example.com", "example.com/path", "local", "foo_.com"]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                normalize(bad)

    @patch("update.MIN_DOMAINS", 1)
    def test_convert(self):
        data = {"createdAt": "2026-12-03T16:03:51.625Z", "trackers": [
            {"hostnames": ["example.com", "EXAMPLE.COM", "sub.example.com", "*.example.com"]}
        ]}
        content, count, rejected = convert(data)
        self.assertEqual((count, rejected), (2, 1))
        self.assertEqual([x for x in content.splitlines() if not x.startswith("#")],
                         ["0.0.0.0 example.com", "0.0.0.0 sub.example.com"])

    @patch("update.verify_license")
    @patch("update.fetch")
    def test_download_pinned_revision(self, fetch, check):
        revision = "a" * 40
        fetch.side_effect = [
            ('[{"id":"' + revision + '"}]').encode(),
            b'{"trackers":[]}',
        ]
        data, actual = download()
        self.assertEqual((data, actual), (b'{"trackers":[]}', revision))
        check.assert_called_once_with(revision)
        self.assertIn(revision, fetch.call_args.args[0])

    @patch("update.fetch", return_value=b"changed license")
    def test_license_guard(self, fetch):
        with self.assertRaisesRegex(ValueError, "licence"):
            verify_license("a" * 40)

    def test_empty(self):
        with self.assertRaises(ValueError):
            convert({"createdAt": "2026-12-03T16:03:51Z", "trackers": []})

    def test_atomic_reject_drop(self):
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory) / "hosts.txt"
            original = "".join(f"0.0.0.0 t{i}.example.com\n" for i in range(10))
            p.write_text(original)
            with self.assertRaises(ValueError):
                write_atomic(p, "0.0.0.0 example.com\n", 1)
            self.assertEqual(p.read_text(), original)


if __name__ == "__main__":
    unittest.main()
