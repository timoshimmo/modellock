---
name: secure-file-ingestion
description: Review or implement secure upload, archive extraction, parsing and untrusted 3D file processing. Use whenever accepting, unpacking or processing user-supplied model files.
---

# Secure file-ingestion workflow

Treat IFC, FBX, textures, linked assets and archives as untrusted. Validate type/signature, size, count, path and decompression limits; defend against path traversal, decompression bombs, malformed parser inputs and SSRF. Scan as appropriate, isolate parsers in resource-limited workers, restrict network egress, store files outside executable paths and avoid logging file content. Preserve original files immutably, hash them, record provenance and enforce ownership.

Fail closed when critical import eligibility policy is undefined. Do not process real customer files until security/privacy approvals and processor terms are in place.
