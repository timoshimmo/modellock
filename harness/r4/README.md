# Licensed route trial · 29 December 2026 UTC

The [18 cells](routes.csv) supplement the [planning register](../../docs/stage-0/route-access.csv). Local PATH, /opt, Debian package and project operator records provided Blender only. Missing seat evidence leaves a path untested. No build was established as unavailable. [Six fixture rows](fixtures.csv) refer to repeat B. [Both inventories](runs.json) store A then B in order, including source and companion hashes. Each trial used a fresh private directory. No raw assets, credentials, vendor binaries or customer material are included.

## Rights and scope

Codex generated R4-FX01 and R4-FX02 from the original [author script](blender/author.py) for internal synthetic testing at the user's request. No third-party scene, linked library, font or texture inputs. Scope is local experimentation and reporting aggregate findings. Retain raw material privately only for replay under project controls. No customer processing, licensed commercial seat, operator signature, legal distribution review or publication clearance is inferred. The independent board challenged the methodology, with human review pending for every row. Recheck on any component, licence, route, profile, input or operator change.

- Debian blender and blender-data 4.3.2+dfsg-2 (GPL-2+ in /usr/share/doc/blender/copyright), packaged io_scene_fbx 5.12.5 (GPL-2.0-or-later). Binary SHA-256 0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4. See [authoring and reader settings](blender/README.md) and per-run fbx.json.
- Blender 5.1.0 Python module GPL-3.0 from PyPI metadata and Bonsai 0.8.5 GPL-3.0-or-later from its manifest. IfcOpenShell core 0.8.5 writer and 0.8.4 reader (LGPLv3+ package metadata). Reader native wrapper SHA-256 698728af5d3ae2c21dd2e66bf32e4bcabcb99333726a99c56b331033e4437826. Do not infer identical terms for all bundled dependencies.
- Linux x86_64, system Python 3.13.5 for bpy and Python 3.12.14 for the locked Lab06 reader. Only the generated controls enter the host workers. They share the host filesystem. Seccomp and resource limits apply, with a 120 CPU-second limit for bpy startup. This is separate from the R3 VM trial.

## Interpretation

[Blender FBX](FX02/fbx.json) exercises saved and reopened geometry, two views and two coated materials. Ordered faces agree. Peak corresponding vertex drift was about 2.39 × 10⁻⁷ m. Coats fall to zero, transforms and clipping differ and active selection disappears. An ID uniquely suggests Primary. No automatic rebinding or tolerance approval.

[Bonsai IFC4](FX02/native.json) uses the reopened world mesh snapshot and authored material name and base RGB to construct new Blender meshes in bpy. The [script](bonsai/export.py) invokes Bonsai create_project, assign_class and save_project with default hierarchy and IFC4 DesignTransferView, metre units, two IfcBuildingElementProxy objects and no geographic control. It uses Blender's restricted registration context during activation. Optional Brick/SQL integration warnings (pkg_resources, brickschema and SQLAlchemy) were observed. Those paths were not exercised. GUIDs are newly assigned and checked per export. [Separate reader](ifc/read_bonsai.py) found zero validator messages, matching oriented world triangles and named surface styles but no direct IfcMaterial associations. Rendered diffuse values cannot be assumed to equal base RGB. The handoff deliberately excludes cameras, coat and full shader graphs. No claim about desktop UI or the add-on's ability to transfer omitted content.

[Custom conversion](FX02/ifc.json) uses the same reopened source through [converter v1](ifc/convert.py), IFC4 metre proxies, fixed header time for replay, derived identifiers, baked placement and material names. The same library reads its output. No additional application credit. All probes lack the full corpus, large site control, external dependencies, independent geometry approval and human quality scores.

## Replay from clean scratch

Prepare a fresh private dependency directory with the official Linux x64 CPython 3.13 archives below. Verify against the upstream release and PyPI SHA-256 records before extraction. These are preparation instructions for trusted packages only.

```sh
set -eu
base=$(mktemp -d)
export BONSAI_DEPS="$base/deps" ML06_DEPS=/tmp/ml07deps
(
  cd "$base"
  curl -fsSL https://github.com/IfcOpenShell/IfcOpenShell/releases/download/bonsai-0.8.5/bonsai_py313-0.8.5-linux-x64.zip -o b.zip
  curl -fsSL https://files.pythonhosted.org/packages/a5/b9/bcd380708380baf759bd9c422f370294ab750535c869f809b447e7836917/bpy-5.1.0-cp313-cp313-manylinux_2_28_x86_64.whl -o bpy.whl
  echo '169fc29ef06f731c7cdc4db3c7ddb177a2ce9f96a90999893a535db3401713a3  b.zip' | sha256sum -c
  echo '5b557f65902e4c84caf8b413d9bc6aceb660a5ca934e65f6c16e4ee91dc4cd4f  bpy.whl' | sha256sum -c
  unzip -q b.zip
  for wheel in bonsai/wheels/*.whl bpy.whl; do unzip -qo "$wheel" -d deps; done
)
bash harness/r4/run.sh "$base/trial"
```

The [checker](record.py) requires exact stable JSON and custom IFC bytes. The blend file, FBX, native IFC and ID sidecar are independently inventoried each time. Their raw hashes need not repeat due to embedded paths, creation metadata and generated IDs. Stable observations do not cover arbitrary metadata or every possible change. Withdraw results on drift, retain diagnostics and repeat after review.
