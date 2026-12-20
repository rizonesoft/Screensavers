import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("sdk_ready", ROOT / "tools/sdk_ready.py")
sdk_ready = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sdk_ready)

NEED = {"methods": {"ID3D11Device": ["CreateTexture3D"]}, "header": ["IM_GPU_LOST"], "sections": ["D09 T03 §6"]}
HAS = {"abi/tiers.json": json.dumps({"tiers": [{}, {"methods": {"ID3D11Device": ["CreateTexture3D"]}}]}),
       "include/impossible/gpu.h": "IM_GPU_LOST = 6,", "todo/implementation-plan.md": "| [x]    | D09 T03 §6  | Draw | none | 6 |\n"}


class SdkReady(unittest.TestCase):
    def test_ready_when_all_is_there(self):
        self.assertEqual(sdk_ready.missing(NEED, HAS.get), [])

    def test_each_missing_thing_holds_the_row(self):
        for path, without in (("abi/tiers.json", '{"tiers": []}'), ("include/impossible/gpu.h", "IM_GPU_LOST_X"),
                              ("todo/implementation-plan.md", "| [ ]    | D09 T03 §6  | Draw | none | 6 |\n")):
            with self.subTest(path):
                self.assertEqual(len(sdk_ready.missing(NEED, {**HAS, path: without}.get)), 1)

    def test_windows_host_needs_each_public_primitive_in_its_header(self):
        need = json.loads((ROOT / "tools/sdk_needs.json").read_text())["windows"]
        headers = {path: " ".join(names) for path, names in need["api"].items()}
        self.assertEqual(sdk_ready.missing(need, headers.get), [])
        for path, names in need["api"].items():
            for name in names:
                changed = {**headers, path: headers[path].replace(name, name + "_other")}
                self.assertEqual(sdk_ready.missing(need, changed.get), [name])
        self.assertTrue(sdk_ready.missing(need, HAS.get))

    def test_no_sdk_is_not_ready(self):
        self.assertTrue(sdk_ready.missing(NEED, lambda path: ""))


if __name__ == "__main__":
    unittest.main()
