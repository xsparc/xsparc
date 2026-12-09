import copy
import importlib.util
import json
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("catalog", ROOT / "scripts/catalog.py")
CATALOG = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CATALOG)


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(
            (ROOT / "catalog/projects.json").read_text(encoding="utf-8")
        )

    def test_complete_deterministic_render(self):
        result = CATALOG.generate(self.data)
        self.assertEqual(result, CATALOG.generate(self.data))
        self.assertEqual(result.count("<article "), 21)
        self.assertNotIn("<!--CARDS-->", result)
        self.assertNotIn("{{COUNT}}", result)

    def test_text_is_escaped_not_executable(self):
        self.data["projects"][0]["title"] = '<img src=x onerror="alert(1)">'
        self.data["projects"][0]["tags"] = ["</p><script>alert(1)</script>"]
        result = CATALOG.generate(self.data)
        self.assertNotIn("<img src=x", result)
        self.assertNotIn("<script>alert(1)</script>", result)
        self.assertIn("&lt;img", result)

    def test_invalid_or_ambiguous_metadata_rejected(self):
        cases = []
        for field, value in (
            ("repo", "../private"),
            ("category", "Unknown"),
            ("tags", []),
            ("summary", ""),
        ):
            data = copy.deepcopy(self.data)
            data["projects"][0][field] = value
            cases.append(data)
        data = copy.deepcopy(self.data)
        data["projects"].append(copy.deepcopy(data["projects"][0]))
        cases.append(data)
        for data in cases:
            with (
                self.subTest(data=data["projects"][0]["repo"]),
                self.assertRaises(ValueError),
            ):
                CATALOG.validate(data)

    def test_inventory_filters_forks_archives_private_and_other_owners(self):
        def repo(name, **extra):
            return {
                "name": name,
                "owner": {"login": "xsparc"},
                "private": False,
                "fork": False,
                "archived": False,
                **extra,
            }

        inventory = [repo(p["repo"]) for p in self.data["projects"]]
        inventory += [
            repo("forked", fork=True),
            repo("old", archived=True),
            repo("private", private=True),
            repo("other", owner={"login": "other"}),
        ]
        CATALOG.compare_inventory(self.data["projects"], inventory)
        with self.assertRaisesRegex(ValueError, "missing=.*new-project"):
            CATALOG.compare_inventory(
                self.data["projects"], inventory + [repo("new-project")]
            )
        with self.assertRaisesRegex(ValueError, "extra=.*aeroloop"):
            CATALOG.compare_inventory(self.data["projects"], inventory[1:])

    def test_inventory_paginates_and_fails_closed_on_oversize(self):
        responses = []
        for data in ([{}] * 100, [{"name": "last"}]):
            response = mock.MagicMock()
            response.__enter__.return_value.read.return_value = json.dumps(
                data
            ).encode()
            responses.append(response)
        with mock.patch.object(
            CATALOG.urllib.request, "urlopen", side_effect=responses
        ) as call:
            self.assertEqual(len(CATALOG.fetch_inventory()), 101)
            self.assertIn("page=2", call.call_args.args[0].full_url)
        response = mock.MagicMock()
        response.__enter__.return_value.read.return_value = b" " * (4 * 1024 * 1024 + 1)
        with (
            mock.patch.object(CATALOG.urllib.request, "urlopen", return_value=response),
            self.assertRaises(ValueError),
        ):
            CATALOG.fetch_inventory()


if __name__ == "__main__":
    unittest.main()
