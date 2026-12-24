"""The README shows the banners of Impossible Brand, and the copies are the bytes Brand published."""

import hashlib
import json
import os
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Banners(unittest.TestCase):
    def test_copies_are_brands(self):
        record = json.loads((ROOT / "site/copies.json").read_text(encoding="utf-8"))["copies"]
        banners = next(row for row in record if row["name"] == "banners")
        self.assertEqual(banners["owner"], "rizonesoft/ImpossibleBrand")
        self.assertRegex(banners["commit"], r"^[0-9a-f]{40}$")
        digests = {name.removeprefix("identity/"): digest for name, digest in banners["files"].items()}
        self.assertEqual(set(digests), {"banner-light.png", "banner-dark.png", "social-preview.png"})
        for name, digest in digests.items():
            with self.subTest(name):
                self.assertEqual(hashlib.sha256((ROOT / "identity" / name).read_bytes()).hexdigest(), digest)

    @unittest.skipIf(os.environ.get("REPAIR"), "prose is a person's to mend, and holds up no repair and no website")
    def test_readme_shows_them_by_theme(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for theme in ("light", "dark"):
            self.assertIn(
                f'<source media="(prefers-color-scheme: {theme})" srcset="identity/banner-{theme}.png">', readme
            )
        self.assertRegex(readme, r'<img alt="[^"]{40,}" src="identity/banner-light\.png"')


if __name__ == "__main__":
    unittest.main()
