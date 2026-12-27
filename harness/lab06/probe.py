"""Check actual denials and YARA plumbing using harmless bytes."""
import hashlib
import json
import resource
import socket
from pathlib import Path

import yara

for family in (socket.AF_INET, socket.AF_INET6, socket.AF_UNIX):
    try:
        socket.socket(family)
    except PermissionError:
        continue
    raise RuntimeError("socket creation allowed")

rules = yara.compile(source='rule LabMarker { strings: $a = "ML06_INERT_CONTROL" condition: $a }')
results = []
for case, body, expected in [
    ("Y01", b"ML06_INERT_CONTROL", "QUARANTINE"),
    ("Y02", b"ordinary synthetic bytes", "NO_MARKER"),
]:
    actual = "QUARANTINE" if rules.match(data=body, timeout=1) else "NO_MARKER"
    if actual != expected:
        raise RuntimeError(case)
    results.append(dict(id=case, sha256=hashlib.sha256(body).hexdigest(),
                        expected=expected, actual=actual, status="PASS"))
for name in ("model.ifc", "model.fbx", "texture.png"):
    if Path(name).exists():
        body = Path(name).read_bytes()
        if rules.match(data=body, timeout=1):
            raise RuntimeError("marker detected")
        results.append(dict(id=name, sha256=hashlib.sha256(body).hexdigest(),
                            expected="NO_MARKER", actual="NO_MARKER", status="PASS"))

Path("probe.json").write_text(json.dumps({
    "socket_creation_denied": ["IPv4", "IPv6", "Unix"],
    "limits": {name: resource.getrlimit(getattr(resource, "RLIMIT_" + name))[0]
               for name in ("CPU", "AS", "CORE", "NPROC", "NOFILE", "FSIZE")},
    "yara": yara.__version__, "controls": results,
}))
