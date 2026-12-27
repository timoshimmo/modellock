---
name: compatibility-lab
description: Plan or execute a specific IFC/FBX compatibility test route and record provenance and evidence. Use when adding or validating source application/exporter/importer combinations.
---

# IFC/FBX compatibility lab

Cover all Phase 1 source applications: Revit, SketchUp Pro, Archicad, Rhino/VisualARQ, Vectorworks, Allplan, Blender/Bonsai, Civil 3D and 3ds Max. Test IFC and FBX routes wherever actually available; unavailable routes must be explicitly marked, not invented.

For every fixture record source application and exact version, exporter/plugin and version, export route/settings, format/schema/variant, fixture ID and hash, importer/adapter build, recovered content, losses, warnings, geometry/material/camera outcomes, date, reviewer and evidence artefact.

Never publish a general compatibility claim from a single route or stale test. Tie compatibility to the exact application/version/export route/importer build and freshness policy. Use `templates/compatibility-fixture-template.csv`.
