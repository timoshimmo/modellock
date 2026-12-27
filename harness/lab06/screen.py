"""E02 inert controls only. No file inputs, extraction, network, or real scanner."""

from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import stat
import unicodedata
from zipfile import BadZipFile, ZipFile, ZipInfo, ZIP_DEFLATED, ZIP_STORED


# Deliberately tiny lab limits. Resource enforcement belongs to the supervisor.
LIMITS = {
    "request_bytes": 4096, "part_bytes": 1024, "entries": 4,
    "path_bytes": 48, "path_depth": 3, "archive_nesting": 0,
    "expansion_ratio": 16, "expanded_bytes": 512, "asset_bytes": 256,
    "width": 32, "height": 32, "pixels": 512, "triangles": 64,
}
OK = "CONTINUE_LAB_ONLY"
IFC = (b"ISO-10303-21;\nHEADER;\nFILE_SCHEMA(('IFC4'));\nENDSEC;\n"
       b"DATA;\nENDSEC;\nEND-ISO-10303-21;")
FBX = b"Kaydara FBX Binary  \x00\x1a\x00" + (7400).to_bytes(4, "little")


def digest(data):
    return sha256(data).hexdigest()


def encode(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()


def limits(**values):
    for name, value in values.items():
        if type(value) is not int or value < 0:
            return "INVALID_DECLARATION"
        if value > LIMITS[name]:
            return "LIMIT_" + name.upper()
    return OK


def path_check(name):
    parts = name.split("/")
    if (":" in name or "\\" in name or any(ord(c) < 32 for c in name)
            or any(not part or part.endswith((" ", ".")) for part in parts)):
        return "UNSAFE_PATH"
    return limits(path_bytes=len(name.encode()), path_depth=len(parts))


def make_bundle(entries):
    """Build only the fixed, tiny fixtures below. Never unpack onto disk."""
    stream = BytesIO()
    with ZipFile(stream, "w") as output:
        for name, content, kind in entries:
            info = ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = kind << 16
            info.compress_type = ZIP_DEFLATED
            output.writestr(info, content)
    return stream.getvalue()


def inspect_bundle(payload, manifest):
    if len(payload) > LIMITS["request_bytes"]:
        return "LIMIT_REQUEST_BYTES"
    seen = set()
    total = 0
    try:
        with ZipFile(BytesIO(payload)) as bundle:
            if len(bundle.infolist()) > LIMITS["entries"]:
                return "LIMIT_ENTRIES"
            for item in bundle.infolist():
                name = item.orig_filename
                check = path_check(name)
                if check != OK:
                    return check
                key = unicodedata.normalize("NFC", name).casefold()
                if key in seen:
                    return "PATH_COLLISION"
                seen.add(key)
                if not stat.S_ISREG(item.external_attr >> 16):
                    return "LINK_OR_SPECIAL"
                if item.flag_bits & 1 or item.compress_type not in (ZIP_STORED, ZIP_DEFLATED):
                    return "OPAQUE_ARCHIVE"
                if item.file_size > LIMITS["asset_bytes"]:
                    return "LIMIT_ASSET_BYTES"
                if item.file_size > LIMITS["expansion_ratio"] * item.compress_size:
                    return "LIMIT_EXPANSION_RATIO"
                content = bytearray()
                with bundle.open(item) as source:
                    while True:
                        remaining = min(LIMITS["expanded_bytes"] - total,
                                        LIMITS["asset_bytes"] - len(content))
                        chunk = source.read(min(64, remaining + 1))
                        if not chunk:
                            break
                        total += len(chunk)
                        if total > LIMITS["expanded_bytes"]:
                            return "LIMIT_EXPANDED_BYTES"
                        if len(content) + len(chunk) > LIMITS["asset_bytes"]:
                            return "LIMIT_ASSET_BYTES"
                        content.extend(chunk)
                if content.startswith(b"PK\x03\x04") or name.lower().endswith(".zip"):
                    return "LIMIT_ARCHIVE_NESTING"
                if name not in manifest or digest(content) != manifest[name]:
                    return "ASSET_INTEGRITY"
            if len(seen) != len(manifest):
                return "MISSING_ASSET"
    except (BadZipFile, NotImplementedError, EOFError):
        return "OPAQUE_ARCHIVE"
    return OK


def envelope(data, fmt, mime):
    """Signature probes only. Neither a valid schema nor a full parse is implied."""
    if fmt == "IFC" and mime == "application/x-step":
        if not data.startswith(b"ISO-10303-21;"):
            return "SIGNATURE_MISMATCH"
        if not data.endswith(b"END-ISO-10303-21;"):
            return "TRUNCATED_IFC"
        if b"FILE_SCHEMA(('IFC4'));" not in data:
            return "UNKNOWN_SCHEMA"
    elif fmt == "FBX" and mime == "application/octet-stream":
        if not data.startswith(FBX[:23]):
            return "SIGNATURE_MISMATCH"
        if len(data) < 27:
            return "TRUNCATED_FBX"
        if int.from_bytes(data[23:27], "little") != 7400:
            return "UNKNOWN_VARIANT"
        if len(data) == 27:
            return "MISSING_FBX_BODY"
    else:
        return "TYPE_MISMATCH"
    return "HEADER_ONLY"


def reference(name, supplied):
    if path_check(name) != OK:
        return "DENY_REFERENCE"
    return OK if name in supplied else "MISSING_DEPENDENCY"


def receipt(data, generation, length, hash_value, authorized):
    if not authorized:
        return "ACCESS_DENIED"
    if generation != "synthetic-1":
        return "STALE_GENERATION"
    if length != len(data) or digest(data) != hash_value:
        return "INTEGRITY_MISMATCH"
    return OK


def main():
    results = []

    def record(case, expected, actual, payload=b"", **parameters):
        # Parameters form the fixture for declaration-only and scanner-stub cases.
        data = payload or encode(parameters)
        results.append({
            "id": "E02-" + case, "sha256": digest(data), "bytes": len(data),
            "parameters": parameters, "expected": expected, "actual": actual,
            "status": "PASS" if expected == actual else "FAIL",
        })

    for name, cap in LIMITS.items():
        for label, value in (("below", cap - 1), ("at", cap), ("over", cap + 1)):
            if value < 0:
                continue
            want = "LIMIT_" + name.upper() if label == "over" else OK
            record(name + "-" + label, want, limits(**{name: value}),
                   declaration=name, value=value, cap=cap)

    for case, data, generation, authorized, expected in [
        ("received", IFC, "synthetic-1", True, OK),
        ("tampered", IFC[:-1] + b"!", "synthetic-1", True, "INTEGRITY_MISMATCH"),
        ("short", IFC[:-1], "synthetic-1", True, "INTEGRITY_MISMATCH"),
        ("revoked", IFC, "synthetic-1", False, "ACCESS_DENIED"),
        ("stale", IFC, "synthetic-2", True, "STALE_GENERATION"),
    ]:
        record(case, expected, receipt(data, generation, len(IFC), digest(IFC), authorized),
               data, generation=generation, authorized=authorized,
               pinned_sha256=digest(IFC), pinned_length=len(IFC))

    for case, data, fmt, mime, expected in [
        ("ifc-envelope", IFC, "IFC", "application/x-step", "HEADER_ONLY"),
        ("ifc-short", IFC[:-1], "IFC", "application/x-step", "TRUNCATED_IFC"),
        ("ifc-schema", IFC.replace(b"IFC4", b"NONE"), "IFC", "application/x-step", "UNKNOWN_SCHEMA"),
        ("fbx-short", FBX[:-1], "FBX", "application/octet-stream", "TRUNCATED_FBX"),
        ("fbx-variant", FBX[:23] + bytes(4), "FBX", "application/octet-stream", "UNKNOWN_VARIANT"),
        ("fbx-empty", FBX, "FBX", "application/octet-stream", "MISSING_FBX_BODY"),
        ("format", FBX, "IFC", "application/x-step", "SIGNATURE_MISMATCH"),
        ("mime", IFC, "IFC", "text/plain", "TYPE_MISMATCH"),
    ]:
        record(case, expected, envelope(data, fmt, mime), data, fmt=fmt, mime=mime)

    regular = stat.S_IFREG

    def member(name, content=b"sample"):
        return name, content, regular

    blocks = [member(str(i), bytes(range(256))) for i in range(2)]
    for case, entries, expected in [
        ("bundle", [member("assets/map")], OK),
        ("parent", [member("../sample")], "UNSAFE_PATH"),
        ("root", [member("/sample")], "UNSAFE_PATH"),
        ("windows", [member("C:\\sample")], "UNSAFE_PATH"),
        ("link", [("alias", b"sample", stat.S_IFLNK)], "LINK_OR_SPECIAL"),
        ("case", [member("A"), member("a")], "PATH_COLLISION"),
        ("unicode", [member("é"), member("e\u0301")], "PATH_COLLISION"),
        ("depth", [member("a/b/c/d")], "LIMIT_PATH_DEPTH"),
        ("long", [member("a" * 49)], "LIMIT_PATH_BYTES"),
        ("count", [member(str(i)) for i in range(5)], "LIMIT_ENTRIES"),
        ("nested", [member("child.zip")], "LIMIT_ARCHIVE_NESTING"),
        ("ratio", [member("small", bytes(128))], "LIMIT_EXPANSION_RATIO"),
        ("size", [member("asset", bytes(257))], "LIMIT_ASSET_BYTES"),
        ("expanded-at", blocks, OK),
        ("expanded-over", blocks + [member("2", b"x")], "LIMIT_EXPANDED_BYTES"),
        ("manifest", [member("asset")], "ASSET_INTEGRITY"),
        ("absent", [member("model")], "MISSING_ASSET"),
        ("opaque", [member("model")], "OPAQUE_ARCHIVE"),
    ]:
        manifest = {name: digest(content) for name, content, _ in entries}
        payload = make_bundle(entries)
        if case == "manifest":
            manifest["asset"] = digest(b"original")
        if case == "absent":
            manifest["texture"] = digest(b"original")
        if case == "opaque":
            payload = payload[:4]
        record(case, expected, inspect_bundle(payload, manifest), payload,
               manifest_sha256=digest(encode(manifest)))

    for case, name, expected in [
        ("local", "assets/map", OK),
        ("texture", "assets/missing.png", "MISSING_DEPENDENCY"),
        ("linked-model", "missing.ifc", "MISSING_DEPENDENCY"),
        ("remote", "https://example.invalid/map", "DENY_REFERENCE"),
        ("outside", "../asset", "DENY_REFERENCE"),
    ]:
        record(case, expected, reference(name, {"assets/map"}), reference=name)

    for verdict, expected in [
        ("clean", OK), ("detected", "QUARANTINE"), ("timeout", "QUARANTINE"),
        ("stale", "QUARANTINE"), ("unavailable", "QUARANTINE"), ("unknown", "QUARANTINE"),
    ]:
        disposition = OK if verdict == "clean" else "QUARANTINE"
        record("scanner-" + verdict, expected, disposition, scanner_stub=verdict)

    with Path("screen.json").open("x", encoding="utf-8") as out:
        json.dump(results, out, indent=2, sort_keys=True)
        out.write("\n")
    return int(any(r["status"] != "PASS" for r in results))


if __name__ == "__main__":
    raise SystemExit(main())
