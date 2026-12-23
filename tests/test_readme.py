"""The README shows the banners of Impossible Brand, and the copies are the bytes Brand published."""

import hashlib
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Banners(unittest.TestCase):
    def test_copies_are_brands(self):
        record = (ROOT / "identity/README.md").read_text(encoding="utf-8")
        self.assertRegex(record, r"ImpossibleBrand\) at commit [0-9a-f]{40}")
        digests = dict(re.findall(r"^\| `([\w.-]+)` \|.*\| `([0-9a-f]{64})` \|$", record, re.M))
        self.assertEqual(set(digests), {"banner-light.png", "banner-dark.png", "social-preview.png"})
        for name, digest in digests.items():
            with self.subTest(name):
                self.assertEqual(hashlib.sha256((ROOT / "identity" / name).read_bytes()).hexdigest(), digest)

    def test_readme_shows_them_by_theme(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for theme in ("light", "dark"):
            self.assertIn(
                f'<source media="(prefers-color-scheme: {theme})" srcset="identity/banner-{theme}.png">', readme
            )
        self.assertRegex(readme, r'<img alt="[^"]{40,}" src="identity/banner-light\.png"')


if __name__ == "__main__":
    unittest.main()
