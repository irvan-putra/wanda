#!/usr/bin/env python3
"""Print a summary of a .glb or .vrm avatar file.

Usage: python3 scripts/inspect_avatar.py avatar.vrm [--json]
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glb import GlbError, read_glb  # noqa: E402


def triangle_count(gltf):
    """Count triangles from indexed or plain triangle primitives."""
    accessors = gltf.get("accessors", [])
    total = 0
    for mesh in gltf.get("meshes", []):
        for prim in mesh.get("primitives", []):
            if prim.get("mode", 4) != 4:
                continue
            if "indices" in prim:
                count = accessors[prim["indices"]].get("count", 0)
            else:
                pos = prim.get("attributes", {}).get("POSITION")
                count = accessors[pos].get("count", 0) if pos is not None else 0
            total += count // 3
    return total


def vrm_info(gltf):
    ext = gltf.get("extensions", {})
    if "VRMC_vrm" in ext:
        meta = ext["VRMC_vrm"].get("meta", {})
        return {"vrm": "1.0", "name": meta.get("name"),
                "license_url": meta.get("licenseUrl"),
                "avatar_permission": meta.get("avatarPermission"),
                "commercial_usage": meta.get("commercialUsage"),
                "credit_notation": meta.get("creditNotation")}
    if "VRM" in ext:
        meta = ext["VRM"].get("meta", {})
        return {"vrm": "0.x", "name": meta.get("title"),
                "license_name": meta.get("licenseName"),
                "allowed_user": meta.get("allowedUserName"),
                "commercial_usage": meta.get("commercialUssageName"),
                "other_license_url": meta.get("otherLicenseUrl")}
    return None


def summarize(path):
    gltf, bin_len, version = read_glb(path)
    skins = gltf.get("skins", [])
    return {
        "file": os.path.basename(path),
        "glb_version": version,
        "generator": gltf.get("asset", {}).get("generator"),
        "meshes": len(gltf.get("meshes", [])),
        "triangles": triangle_count(gltf),
        "materials": len(gltf.get("materials", [])),
        "textures": len(gltf.get("textures", [])),
        "images": len(gltf.get("images", [])),
        "nodes": len(gltf.get("nodes", [])),
        "skins": len(skins),
        "joints": sum(len(s.get("joints", [])) for s in skins),
        "animations": len(gltf.get("animations", [])),
        "extensions_used": sorted(gltf.get("extensionsUsed", [])),
        "binary_bytes": bin_len,
        "vrm": vrm_info(gltf),
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("path")
    ap.add_argument("--json", action="store_true", help="print JSON")
    args = ap.parse_args(argv)
    try:
        info = summarize(args.path)
    except (OSError, GlbError) as err:
        print("error: %s" % err, file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(info, indent=2))
        return 0
    for key, value in info.items():
        if key == "vrm":
            continue
        print("%-16s %s" % (key, value))
    if info["vrm"]:
        print("--- VRM metadata (license matters before converting) ---")
        for key, value in info["vrm"].items():
            print("%-18s %s" % (key, value))
    else:
        print("not a VRM file (no VRM or VRMC_vrm extension)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
