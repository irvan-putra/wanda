"""Minimal reader for glTF binary (.glb) files, which VRM files also are.

Standard library only. It reads the JSON chunk and gives the binary chunk size.
"""
import json
import struct

MAGIC = 0x46546C67  # "glTF"
CHUNK_JSON = 0x4E4F534A
CHUNK_BIN = 0x004E4942


class GlbError(Exception):
    pass


def read_glb(path):
    """Return (gltf_json_dict, bin_chunk_length, glb_version)."""
    with open(path, "rb") as f:
        data = f.read()
    return parse_glb(data)


def parse_glb(data):
    if len(data) < 20:
        raise GlbError("file too short to be a .glb")
    magic, version, length = struct.unpack_from("<III", data, 0)
    if magic != MAGIC:
        raise GlbError("not a glTF binary file (bad magic)")
    if length > len(data):
        raise GlbError("header length is larger than the file")
    offset = 12
    gltf = None
    bin_len = 0
    while offset + 8 <= length:
        chunk_len, chunk_type = struct.unpack_from("<II", data, offset)
        offset += 8
        chunk = data[offset:offset + chunk_len]
        if chunk_type == CHUNK_JSON:
            try:
                gltf = json.loads(chunk.decode("utf-8"))
            except ValueError as err:
                raise GlbError("JSON chunk is not valid: %s" % err)
        elif chunk_type == CHUNK_BIN:
            bin_len = chunk_len
        offset += chunk_len
    if gltf is None:
        raise GlbError("no JSON chunk found")
    return gltf, bin_len, version


def build_glb(gltf, bin_data=b""):
    """Build a .glb from a dict. Used by the tests to make tiny sample files."""
    js = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
    js += b" " * (-len(js) % 4)
    body = struct.pack("<II", len(js), CHUNK_JSON) + js
    if bin_data:
        bin_data += b"\0" * (-len(bin_data) % 4)
        body += struct.pack("<II", len(bin_data), CHUNK_BIN) + bin_data
    return struct.pack("<III", MAGIC, 2, 12 + len(body)) + body
