#!/usr/bin/env python3
"""Check a VRM file's humanoid bones against the VRM 1.0 required list.

The required list follows the VRM 1.0 humanoid specification
(vrm-c/vrm-specification, VRMC_vrm-1.0/humanoid.md). For VRM 0.x files the spec also
requires chest and neck, so those are reported as a warning.

Usage: python3 scripts/check_humanoid.py avatar.vrm
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glb import GlbError, read_glb  # noqa: E402

REQUIRED_1_0 = [
    "hips", "spine", "head",
    "leftUpperLeg", "leftLowerLeg", "leftFoot",
    "rightUpperLeg", "rightLowerLeg", "rightFoot",
    "leftUpperArm", "leftLowerArm", "leftHand",
    "rightUpperArm", "rightLowerArm", "rightHand",
]
EXTRA_REQUIRED_0_X = ["chest", "neck"]


def bones_in(gltf):
    """Return (version, set of bone names) or (None, set())."""
    ext = gltf.get("extensions", {})
    if "VRMC_vrm" in ext:
        hb = ext["VRMC_vrm"].get("humanoid", {}).get("humanBones", {})
        return "1.0", set(hb.keys())
    if "VRM" in ext:
        hb = ext["VRM"].get("humanoid", {}).get("humanBones", [])
        return "0.x", {b.get("bone") for b in hb if b.get("bone")}
    return None, set()


def check(gltf):
    version, bones = bones_in(gltf)
    if version is None:
        return {"ok": False, "version": None, "missing": [], "warnings": ["not a VRM file"]}
    missing = [b for b in REQUIRED_1_0 if b not in bones]
    warnings = []
    if version == "0.x":
        warnings += ["0.x spec also requires %s" % b
                     for b in EXTRA_REQUIRED_0_X if b not in bones]
    return {"ok": not missing and not warnings, "version": version,
            "missing": missing, "warnings": warnings}


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print(__doc__)
        return 2
    try:
        gltf, _, _ = read_glb(argv[0])
    except (OSError, GlbError) as err:
        print("error: %s" % err, file=sys.stderr)
        return 1
    result = check(gltf)
    print("VRM version:", result["version"])
    print("missing required bones:", ", ".join(result["missing"]) or "none")
    for w in result["warnings"]:
        print("warning:", w)
    print("result:", "OK" if result["ok"] else "PROBLEMS")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
