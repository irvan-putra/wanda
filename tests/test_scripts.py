import contextlib
import io
import os
import struct
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))

import check_humanoid  # noqa: E402
import compat_log  # noqa: E402
import inspect_avatar  # noqa: E402
from glb import CHUNK_BIN, CHUNK_JSON, MAGIC, GlbError, build_glb, parse_glb, read_glb  # noqa: E402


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


# --- glb reader edge cases ---------------------------------------------


def raw_glb(body, magic=MAGIC, length=None, version=2):
    """A .glb whose header and chunks are written by hand, for broken files."""
    return struct.pack("<III", magic, version, 12 + len(body) if length is None else length) + body


class GlbEdgeTests(unittest.TestCase):
    def test_too_short(self):
        with self.assertRaises(GlbError):
            parse_glb(b"x" * 19)

    def test_header_length_beyond_the_file(self):
        data = build_glb({"asset": {"version": "2.0"}})
        with self.assertRaises(GlbError):
            parse_glb(data[:8] + struct.pack("<I", len(data) + 4) + data[12:])

    def test_json_chunk_that_is_not_json(self):
        js = b"{not json}"
        with self.assertRaises(GlbError):
            parse_glb(raw_glb(struct.pack("<II", len(js), CHUNK_JSON) + js))

    def test_no_json_chunk(self):
        body = struct.pack("<II", 4, CHUNK_BIN) + b"\0\0\0\0"
        with self.assertRaises(GlbError):
            parse_glb(raw_glb(body))

    def test_read_glb_reports_a_missing_file(self):
        with self.assertRaises(OSError):
            read_glb("/nonexistent/avatar.vrm")

    def test_an_unknown_chunk_type_is_ignored(self):
        js = b'{"asset":{"version":"2.0"}}'
        body = (struct.pack("<II", len(js), CHUNK_JSON) + js
                + struct.pack("<II", 4, 0x12345678) + b"skip")
        gltf, bin_len, _version = parse_glb(raw_glb(body))
        self.assertEqual(gltf["asset"]["version"], "2.0")
        self.assertEqual(bin_len, 0)

    def test_binary_chunk_length_is_reported(self):
        _gltf, bin_len, version = parse_glb(build_glb({"asset": {"version": "2.0"}}, b"abcd"))
        self.assertEqual((bin_len, version), (4, 2))


# --- avatar summary edge cases -----------------------------------------


class InspectEdgeTests(unittest.TestCase):
    def test_non_triangle_primitive_is_skipped(self):
        gltf = {"meshes": [{"primitives": [{"mode": 1, "attributes": {"POSITION": 0}}]}],
                "accessors": [{"count": 6}]}
        self.assertEqual(inspect_avatar.triangle_count(gltf), 0)

    def test_unindexed_primitive_uses_the_position_count(self):
        gltf = {"meshes": [{"primitives": [{"attributes": {"POSITION": 0}}]}],
                "accessors": [{"count": 9}]}
        self.assertEqual(inspect_avatar.triangle_count(gltf), 3)

    def test_primitive_without_positions_counts_nothing(self):
        self.assertEqual(inspect_avatar.triangle_count(
            {"meshes": [{"primitives": [{"attributes": {}}]}]}), 0)

    def test_zero_x_metadata(self):
        info = inspect_avatar.vrm_info(
            {"extensions": {"VRM": {"meta": {"title": "Old", "allowedUserName": "OnlyAuthor"}}}})
        self.assertEqual(info["vrm"], "0.x")
        self.assertEqual(info["name"], "Old")

    def test_summarize_reads_the_file(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "a.vrm")
            with open(path, "wb") as fh:
                fh.write(build_glb(sample_gltf([], vrm=None), b"abcd"))
            info = inspect_avatar.summarize(path)
        self.assertEqual(info["file"], "a.vrm")
        self.assertEqual(info["binary_bytes"], 4)
        self.assertIsNone(info["vrm"])

    def write_glb(self, directory, gltf):
        path = os.path.join(directory, "avatar.vrm")
        with open(path, "wb") as fh:
            fh.write(build_glb(gltf))
        return path

    def test_main_prints_a_summary(self):
        with tempfile.TemporaryDirectory() as d:
            path = self.write_glb(d, sample_gltf([]))
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                code = inspect_avatar.main([path])
        out = buf.getvalue()
        self.assertEqual(code, 0)
        self.assertIn("VRM metadata", out)
        self.assertIn("Test", out)

    def test_main_prints_json(self):
        with tempfile.TemporaryDirectory() as d:
            path = self.write_glb(d, sample_gltf([]))
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                code = inspect_avatar.main([path, "--json"])
        self.assertEqual(code, 0)
        self.assertIn('"triangles"', buf.getvalue())

    def test_main_says_when_the_file_is_not_a_vrm(self):
        with tempfile.TemporaryDirectory() as d:
            path = self.write_glb(d, {"asset": {"version": "2.0"}})
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                code = inspect_avatar.main([path])
        self.assertEqual(code, 0)
        self.assertIn("not a VRM file", buf.getvalue())

    def test_main_reports_an_unreadable_file(self):
        buf = io.StringIO()
        with contextlib.redirect_stderr(buf):
            code = inspect_avatar.main(["/nonexistent/avatar.vrm"])
        self.assertEqual(code, 1)
        self.assertIn("error:", buf.getvalue())


# --- humanoid check as a command ---------------------------------------


class HumanoidMainTests(unittest.TestCase):
    def write(self, directory, gltf):
        path = os.path.join(directory, "avatar.vrm")
        with open(path, "wb") as fh:
            fh.write(build_glb(gltf))
        return path

    def test_usage(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = check_humanoid.main([])
        self.assertEqual(code, 2)
        self.assertIn("Usage", buf.getvalue())

    def test_complete_avatar_passes(self):
        with tempfile.TemporaryDirectory() as d:
            path = self.write(d, sample_gltf(check_humanoid.REQUIRED_1_0))
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                code = check_humanoid.main([path])
        self.assertEqual(code, 0)
        self.assertIn("result: OK", buf.getvalue())

    def test_missing_bone_fails_and_names_it(self):
        bones = [b for b in check_humanoid.REQUIRED_1_0 if b != "neck"]
        with tempfile.TemporaryDirectory() as d:
            path = self.write(d, sample_gltf(bones, vrm="0.x"))
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                code = check_humanoid.main([path])
        out = buf.getvalue()
        self.assertEqual(code, 1)
        self.assertIn("result: PROBLEMS", out)
        self.assertIn("warning: 0.x spec also requires neck", out)

    def test_a_file_that_is_not_a_vrm_fails(self):
        with tempfile.TemporaryDirectory() as d:
            path = self.write(d, {"asset": {"version": "2.0"}})
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                code = check_humanoid.main([path])
        self.assertEqual(code, 1)
        self.assertIn("warning: not a VRM file", buf.getvalue())

    def test_unreadable_file(self):
        buf = io.StringIO()
        with contextlib.redirect_stderr(buf):
            code = check_humanoid.main(["/nonexistent/avatar.vrm"])
        self.assertEqual(code, 1)
        self.assertIn("error:", buf.getvalue())


# --- compat log as a command -------------------------------------------


class CompatLogMainTests(unittest.TestCase):
    def test_rows_of_a_missing_log_is_empty(self):
        self.assertEqual(compat_log.rows("/nonexistent/log.csv"), [])

    def test_add_show_and_summary(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "log.csv")
            for app, result in (("VRChat", "ok"), ("VRChat", "broken"), ("Warudo", "partial")):
                with contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(compat_log.main(
                        ["--log", path, "add", "--avatar", "a.vrm", "--app", app,
                         "--result", result]), 0)
            show = io.StringIO()
            with contextlib.redirect_stdout(show):
                compat_log.main(["--log", path, "show"])
            self.assertEqual(len(show.getvalue().strip().splitlines()), 3)
            summary = io.StringIO()
            with contextlib.redirect_stdout(summary):
                compat_log.main(["--log", path, "summary"])
            out = summary.getvalue()
        self.assertIn("VRChat", out)
        self.assertIn("ok 1, broken 1", out)
        self.assertIn("Warudo", out)

    def test_summary_of_an_empty_log_prints_nothing(self):
        with tempfile.TemporaryDirectory() as d:
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                code = compat_log.main(["--log", os.path.join(d, "none.csv"), "summary"])
        self.assertEqual(code, 0)
        self.assertEqual(buf.getvalue(), "")


# --- the scripts as a person runs them ---------------------------------
#
# Run as child processes, so the `if __name__ == "__main__"` line of each
# script is executed too, and a broken entry point fails here rather than
# only in someone's terminal.


class CommandLineTests(unittest.TestCase):
    def run_script(self, name, *args):
        return subprocess.run(
            [sys.executable, os.path.join(HERE, "..", "scripts", name)] + list(args),
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

    def test_check_humanoid_entry_point(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "avatar.vrm")
            with open(path, "wb") as fh:
                fh.write(build_glb(sample_gltf(check_humanoid.REQUIRED_1_0)))
            res = self.run_script("check_humanoid.py", path)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("result: OK", res.stdout)

    def test_inspect_avatar_entry_point(self):
        res = self.run_script("inspect_avatar.py", "/nonexistent/avatar.vrm")
        self.assertEqual(res.returncode, 1)
        self.assertIn("error:", res.stderr)

    def test_compat_log_entry_point(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "log.csv")
            res = self.run_script("compat_log.py", "--log", path, "add", "--avatar", "a.vrm",
                                  "--app", "VRChat", "--result", "ok")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("logged", res.stdout)


if __name__ == "__main__":
    unittest.main()
