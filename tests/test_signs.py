"""Font distribution and source coverage checks."""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.check_notices import check, notices


class SignNotices(unittest.TestCase):
    def test_packaged_notices(self):
        check(Path(__file__).resolve().parents[1] / "licenses")
        self.assertEqual(
            dict(notices())["Droid-Sans.txt"].count("END OF TERMS AND CONDITIONS"), 1
        )

    def test_each_notice_required(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for name, text in notices():
                (root / name).write_text(text, encoding="utf8")
            check(root)
            for name, text in notices():
                path = root / name
                path.unlink()
                with self.assertRaises(SystemExit):
                    check(root)
                for replacement in ("", text[:-50]):
                    path.write_text(replacement, encoding="utf8")
                    with self.assertRaises(SystemExit):
                        check(root)
                path.write_text(text, encoding="utf8")
                check(root)
