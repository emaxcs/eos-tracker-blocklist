# SPDX-License-Identifier: GPL-3.0-only
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from update import readme_with_stats, README_START, README_END, schema_manifest, verify_schema, parse_source, main, convert_with_report, convert, download, normalize, verify_license, write_atomic


class ConversionTests(unittest.TestCase):
    def test_normalize(self):
        self.assertEqual(normalize("Example.COM."), "example.com")
        for bad in ["*.example.com", ".example.com", "127.0.0.1",
                    "https://example.com", "example.com/path", "local", "foo_.com"]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                normalize(bad)

    def test_schema_structure(self):
        data = {"createdAt": "x", "trackers": [{"hostnames": ["a"], "name": "a"},
                                               {"hostnames": ["b"], "name": "b"}]}
        baseline = schema_manifest(data, "a" * 40, "b" * 64)
        verify_schema({"createdAt": "y", "trackers": [{"name": "z", "hostnames": ["c", "d"]}]},
                      baseline)
        for changed in [
            {"createdAt": "x", "trackers": data["trackers"], "new": True},
            {"createdAt": "x", "trackers": [{"hostnames": ["a"], "name": "a", "new": []}]},
            {"createdAt": "x", "trackers": [data["trackers"][0], {"hostnames": ["b"]}]},
            {"createdAt": "x", "trackers": [{"hostnames": ["a"], "name": 1}]},
            {"createdAt": "x", "trackers": [{"hostnames": [1], "name": "a"}]},
            {"createdAt": "x", "trackers": [{"hostnames": [], "name": "a"}]},
        ]:
            with self.subTest(changed=changed), self.assertRaisesRegex(ValueError, "schéma JSON amont modifié"):
                verify_schema(changed, baseline)

    def test_json_strict(self):
        for raw in [b'{"x": 1, "x": 2}', b'{"value": NaN}']:
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                parse_source(raw)

    def test_schema_failure_preserves_outputs(self):
        import json
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory)
            base = {"createdAt": "x", "trackers": [{"hostnames": ["a"]}]}
            schema = p / "source-schema.json"
            schema.write_text(json.dumps(schema_manifest(base, None, None)))
            source = p / "source.json"
            source.write_text(json.dumps({**base, "new_field": []}))
            for name in ("hosts.txt", "stats.json", "rejected.txt", "README.md"):
                (p / name).write_text("ancienne version")
            with patch("sys.argv", ["update.py", "--input", str(source),
                                    "--schema", str(schema), "--output", str(p / "hosts.txt"),
                                    "--readme", str(p / "README.md")]):
                with self.assertRaisesRegex(ValueError, "schéma JSON amont modifié"):
                    main()
            for name in ("hosts.txt", "stats.json", "rejected.txt", "README.md"):
                self.assertEqual((p / name).read_text(), "ancienne version")

    @patch("update.MIN_DOMAINS", 1)
    def test_readme_dynamic_stats(self):
        data = {"createdAt": "2026-12-03T16:03:51Z", "trackers": [
            {"hostnames": ["example.com", "*.example.com", ".example.com"]}
        ]}
        _, report, _ = convert_with_report(data, "a" * 40, "b" * 64)
        template = "Intro\n" + README_START + "\nancien contenu\n" + README_END + "\nFin\n"
        rendered = readme_with_stats(template, report)
        self.assertIn("| Entrées uniques exclues | 2 |", rendered)
        self.assertIn("motif générique incompatible avec HOSTS | 1 |", rendered)
        self.assertIn("33,3333 %", rendered)
        self.assertTrue(rendered.startswith("Intro\n"))
        self.assertTrue(rendered.endswith("\nFin\n"))
        self.assertEqual(rendered, readme_with_stats(rendered, report))
        data["trackers"][0]["hostnames"] = ["example.com", "next.example.com"]
        _, report, _ = convert_with_report(data)
        rendered = readme_with_stats(rendered, report)
        self.assertIn("| Entrées uniques exclues | 0 |", rendered)
        self.assertIn("| Aucune exclusion | 0 |", rendered)
        self.assertNotIn("motif générique incompatible", rendered)
        for invalid in ["", README_END + README_START, template + README_START]:
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                readme_with_stats(invalid, report)

    def test_leading_dot_reason(self):
        with self.assertRaisesRegex(ValueError, "point initial"):
            normalize(".example.com")

    @patch("update.MIN_DOMAINS", 1)
    def test_convert(self):
        data = {"createdAt": "2026-12-03T16:03:51.625Z", "trackers": [
            {"hostnames": ["example.com", "EXAMPLE.COM", "sub.example.com", "*.example.com"]}
        ]}
        content, count, rejected = convert(data)
        self.assertEqual((count, rejected), (2, 1))
        self.assertEqual([x for x in content.splitlines() if not x.startswith("#")],
                         ["0.0.0.0 example.com", "0.0.0.0 sub.example.com"])

    @patch("update.MIN_DOMAINS", 1)
    def test_report_reconciles_every_entry(self):
        data = {"createdAt": "2026-12-03T16:03:51Z", "trackers": [
            {"hostnames": ["example.com", "Example.COM.", "*.example.com",
                           "https://example.com/path", "example.com"]},
            {"hostnames": ["*.example.com", "sub.example.com", "127.0.0.1",
                           "foo_.com", "example.com\n#test"]}
        ]}
        content, report, rejected = convert_with_report(data)
        self.assertEqual(report["source_trackers"], 2)
        self.assertEqual(report["source_hostname_occurrences"], 10)
        self.assertEqual(report["source_unique_entries"], 8)
        self.assertEqual(report["duplicate_occurrences"], 2)
        self.assertEqual(report["accepted_unique_source_entries"], 3)
        self.assertEqual(report["normalization_collisions"], 1)
        self.assertEqual(report["normalized_unique_source_entries"], 1)
        self.assertEqual(report["exported_unique_domains"], 2)
        self.assertEqual(report["rejected_unique_entries"], 5)
        self.assertEqual(report["rejected_occurrences"], 6)
        self.assertEqual(sum(report["rejections_by_reason"].values()), 5)
        self.assertIn('"*.example.com"\t2\t', rejected)
        self.assertIn('example.com\\n#test', rejected)
        import hashlib
        self.assertEqual(report["hosts_sha256"], hashlib.sha256(content.encode()).hexdigest())

    @patch("update.MIN_DOMAINS", 1)
    def test_report_deterministic(self):
        data = {"createdAt": "2026-12-03T16:03:51Z", "trackers": [
            {"hostnames": ["example.com", "*.example.com", "sub.example.com"]}
        ]}
        first = convert_with_report(data)
        data["trackers"][0]["hostnames"].reverse()
        self.assertEqual(first, convert_with_report(data))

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
