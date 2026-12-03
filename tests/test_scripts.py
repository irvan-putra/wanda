import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))

import check_humanoid  # noqa: E402
import compat_log  # noqa: E402
import inspect_avatar  # noqa: E402
from glb import GlbError, build_glb, parse_glb  # noqa: E402


def sample_gltf(bones, vrm="1.0"):
    gltf = {
        "asset": {"version": "2.0", "generator": "test"},
        "accessors": [{"count": 6}, {"count": 4}],
        "meshes": [{"primitives": [{"attributes": {"POSITION": 1}, "indices": 0}]}],
        "nodes": [{}],
    }
    if vrm == "1.0":
        gltf["extensions"] = {"VRMC_vrm": {
            "meta": {"name": "Test", "licenseUrl": "https://vrm.dev/licenses/1.0/"},
            "humanoid": {"humanBones": {b: {"node": 0} for b in bones}}}}
    elif vrm == "0.x":
        gltf["extensions"] = {"VRM": {
            "meta": {"title": "Old"},
            "humanoid": {"humanBones": [{"bone": b, "node": 0} for b in bones]}}}
    return gltf


class GlbTests(unittest.TestCase):
    def test_roundtrip(self):
        data = build_glb({"asset": {"version": "2.0"}}, b"abcd")
        gltf, bin_len, version = parse_glb(data)
        self.assertEqual(gltf["asset"]["version"], "2.0")
        self.assertEqual(bin_len, 4)
        self.assertEqual(version, 2)

    def test_bad_magic(self):
        with self.assertRaises(GlbError):
            parse_glb(b"x" * 40)


class InspectTests(unittest.TestCase):
    def test_triangles(self):
        self.assertEqual(inspect_avatar.triangle_count(sample_gltf([])), 2)

    def test_vrm_info(self):
        info = inspect_avatar.vrm_info(sample_gltf([]))
        self.assertEqual(info["vrm"], "1.0")
        self.assertEqual(inspect_avatar.vrm_info(sample_gltf([], vrm=None)), None)


class HumanoidTests(unittest.TestCase):
    def test_complete(self):
        res = check_humanoid.check(sample_gltf(check_humanoid.REQUIRED_1_0))
        self.assertTrue(res["ok"])

    def test_missing(self):
        bones = [b for b in check_humanoid.REQUIRED_1_0 if b != "leftHand"]
        res = check_humanoid.check(sample_gltf(bones))
        self.assertEqual(res["missing"], ["leftHand"])
        self.assertFalse(res["ok"])

    def test_zero_x_needs_chest_and_neck(self):
        res = check_humanoid.check(sample_gltf(check_humanoid.REQUIRED_1_0, vrm="0.x"))
        self.assertEqual(len(res["warnings"]), 2)


class CompatLogTests(unittest.TestCase):
    def test_add_and_summary(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "log.csv")
            compat_log.add(path, "a.vrm", "VRChat", "partial", "flat shaders", "2026-12-03")
            compat_log.add(path, "a.vrm", "VRChat", "ok", "", "2026-12-04")
            self.assertEqual(len(compat_log.rows(path)), 2)
            counts = compat_log.summary(path)["VRChat"]
            self.assertEqual(counts["partial"], 1)
            self.assertEqual(counts["ok"], 1)


if __name__ == "__main__":
    unittest.main()
