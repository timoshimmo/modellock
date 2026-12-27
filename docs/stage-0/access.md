# Source application access and route discovery

The [route register](route-access.csv) follows the identical matrices in Master v1.3 §7 and PRD-003 v1.3 §3. All nine applications have one IFC and one FBX discovery slot. **18 not yet tested, zero unavailable determinations, zero validated routes.** A slot identifies a question about an export path. A run needs its own exact version key. Keep multiple paths under the same slot, with separate records for each build and conversion chain.

## Local evidence · 27 December 2026

Read-only inspection of the Linux x86_64 workspace found one candidate installation. No exporter, importer or test fixture was run.

| Check | Observation | Remaining evidence |
|---|---|---|
| Shell command lookup and Debian package records | `/usr/bin/blender` and packages `blender`, `blender-data` version `4.3.2+dfsg-2` | Confirm runtime build, configuration and operator authorisation. |
| Packaged FBX files | `/usr/share/blender/scripts/addons_core/io_scene_fbx/__init__.py` declares version 5.12.5 and GPL-2.0-or-later. The packaged `export_fbx_bin.py` SHA-256 is `fd494ffc3d8d01e21b028fa05b8bb7739afecfc09e0c8f2e09ef451b5b0e9e05`. | R07-FBX is a candidate for local discovery. Activation, exact emitted format, lawful use and fidelity remain unchecked. The digest identifies one script only. |
| Package paths and Python module discovery | No Bonsai or IfcOpenShell found under the packaged Blender tree or `/opt`. Host Python 3.12.14 did not resolve `bonsai`, `ifcopenshell`, `bpy`, `fbx` or `pyassimp`. | Check the actual Blender environment separately for R07-IFC. Host Python cannot establish which embedded modules work. |
| Other applications and tools | No matching commands on PATH for the other eight authoring applications, VisualARQ, IfcConvert, assimp or FBXConverter. No tracked IFC, FBX or native authoring model located by extension at intake. | Obtain authorised workstation evidence or an operator-supplied export. PATH cannot rule out GUI installations, other machines or existing licences. |

## Who supplies what

1. **Founder or engineering sponsor** identifies an authorised operator and permitted workstation per application. Confirm existing seats, allowed locations and spending limits. Approve any external service, purchase or paid compute separately before use. Never share account passwords, activation keys or raw licence files in Git.
2. **Application operator** authors a synthetic source or obtains written permission for an existing fixture. Supply application edition, full build, OS, exporter or plug-in identity and build, export settings, schema or variant, companion manifest, and expected object, unit, transform, material and camera facts. Include dated, redacted configuration evidence and source and export digests. A partner export with no authoring access must record who can repeat it.
3. **BIM lead** checks version-specific vendor documentation and matches each export to a route ID. For every bridge record each input, output, converter build, settings, digest and known loss. A converted fixture tests the entire chain. Do not attribute its results to direct native export.
4. **Engineering and licence reviewer** check authoring, extension, conversion and importer rights independently. Review IfcOpenShell/Bonsai and any FBX SDK or alternative by exact release, operating system, automation, server use, packaging and redistribution terms. An authoring seat does not grant SDK distribution rights. Record decision, reviewer, date, scope and expiry. Keep source-model and texture rights separate from software licences.
5. **Fixture custodian and Security/Privacy** retain a restricted permission reference, rights holder, authorised uses, storage region, expiry, deletion terms and disclosure limits for each source and dependency. Prefer internally generated models and textures. Public samples still need compatible terms. Quarantine unclear submissions. No customer files, unapproved transfer, remote fetch or processing outside isolated lab controls.
6. **QA** independently verifies route identity and evidence against [the fixture template](../../templates/compatibility-fixture-template.csv). Bind a run to the fixture ID and hash, importer build, settings, profile, operator, environment, date and outcomes per dimension. The tester cannot publish. A publisher reviews limitations, expiry, confidentiality and redactions separately.

## Disposition and evidence

| Observation | Required disposition |
|---|---|
| Missing seat, unsupported local OS, absent documentation, unlicensed converter or unconfirmed build | Keep **Not Yet Tested** and record the access gap, owner and next check. Keep test execution at `NOT_RUN` until attempted. |
| A documented path exists | Record **Native**, **Plugin/Extension** or **Bridge/Conversion** against the exact version and evidence. Keep export discovery, import results and public status separate. |
| No path for a specific build | Before **Unavailable**, retain dated version-specific vendor evidence or written support response, operator inspection of installed export options, checks of plug-in and conversion alternatives, scope, independent reviewer and reassessment trigger. If evidence is inconclusive, retain **Not Yet Tested**. Never count unavailable as a pass. |
| An existing route loses content or fails import | Retain the attempted run and diagnostics. Report dimensions and limitations separately. Do not relabel failure as unavailability. |

Reopen affected records when exporter, converter, adapter, renderer, profile or licence changes. Preserve prior evidence and withhold stale claims. Route coverage follows REG-FR-001, REG-FR-002, REG-FR-008 through REG-FR-011 and REG-QA-101 through REG-QA-104. Path approval and publication remain subject to ML-002-D5-01 and ML-003-D5-01 through ML-003-D5-04. This planning inventory confers no import, publication or production approval.
