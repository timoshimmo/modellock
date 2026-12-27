# Prompt 06 · IFC and FBX lab results

**G0 remains blocked.** On 27 December 2026 we exercised one of the 18 application-format slots, Blender FBX, and two standalone IFC4 controls. Neither format has an approved application route. The [internal matrix](evidence/matrix.csv) records the 17 untested slots, three Blender cases and two independent IFC controls. No route was proven unavailable. No customer registry entry was published.

## What survived the round trip

Each result below compares a synthetic source with a fresh import. A second process repeated each import from the same bytes and produced identical observations. Counts are per case, without doubling repeats. PASS applies only to the listed comparisons. FAIL means at least one exact comparison differed. Numerical residuals are reported separately without assigning a tolerance.

| Evidence and scope | Outcome | Limitation |
|---|---|---|
| [IFC FX01](evidence/ifc-FX01.json) · geometry in mm | PASS 29/29 | Synthetic IFC4 only. Two mapped benches with placement, IDs, hierarchy, handedness, bounds and signed volumes checked against metre values. |
| [IFC FX02](evidence/ifc-FX02.json) · metres, finish and fixture | PASS 40/40 | Ash material, style RGB and pendant geometry. No photometry, texture, UV, camera, variant or environment coverage. |
| [FBX FX01](evidence/fbx-FX01.json) · opening and mirrored instance | FAIL 56/58 matched | World colour disappeared and two named view layers became a single default layer. |
| [FBX FX02](evidence/fbx-FX02.json) · lights, camera, materials and relative PNG | FAIL 63/67 matched | Same two losses, active camera cleared and camera clipping values changed. |
| [FBX FX02 missing](evidence/fbx-FX02.json) · omit only the PNG | FAIL 61/67 matched | Additional material and image checks failed. The negative control correctly detected a 0×0 placeholder. |

**IFC.** The IfcOpenShell 0.8.4 worker accepts only the exact controls it can regenerate. Both had zero default schema validation statements. Physical comparisons round selected values to eight decimal places for these solids. This does not establish general topology equivalence. The generator and parser share a library. Independent cross-vendor files are needed. No Blender/Bonsai IFC export occurred.

**FBX.** Debian Blender 4.3.2+dfsg-2 with bundled io_scene_fbx 5.12.5 exported and reimported binary 7400. The executable reports an unknown upstream build hash. The Debian package and executable digest identify this run. Authoring used right-handed Z-up metres and export specified -Z forward and Y up. Wire metadata records positive X coordinate, Y up, Z front and unit scale 100. The same adapter family read it back. An independent axis interpretation remains open.

Names, classes, lab IDs, parent links, shared mesh, ordered face indices and material assignments matched. Maximum corresponding world vertex distance was 7.153 × 10⁻⁷ m. The rich scene retained the tested UVs, metallic and roughness values, 2×2 image dimensions, light properties and 42 mm perspective camera. Pixel appearance was not evaluated. The near plane changed from 0.10000000149 to 0.09999999404 and the far plane from 1000 to 999.99993896. The active binding was lost even though the object survived. Do not infer a locked view from a camera name. View layers are a limited variant proxy. Embedded textures, linked libraries and full scene configurations still need fixtures.

**Next experiment.** Interoperability should compare the FBX wire camera, environment and layer records with an independent reader to locate exporter versus importer losses. QA should repeat with an embedded map plus a missing relative dependency and a separately authored camera oracle. Keep the path out of verified rendering pending a reviewed mapping and profile.

## Coverage and custody

The [access register](../route-access.csv) is the historical acquisition plan. Use its operator, licence and discovery columns with the current matrix. Revit, SketchUp Pro, Archicad, Rhino/VisualARQ, Vectorworks, Allplan, Civil 3D and 3ds Max lack tested build-specific exports in both formats. Blender IFC lacks a matching Bonsai export. Missing access establishes no conclusion about vendor capability. Obtain rights-cleared exports and exact toolchain settings per [access protocol](../access.md).

All probes, including the texture, were generated locally by the [lab scripts](../../../harness/lab06) for this requested experiment. No external models or third-party textures were used. Local synthetic testing only. Formal intake signatures, redistribution rights and independent human review are pending. FX01/02 denote partial family probes, not completed [catalogue requests](../fixture-catalogue.csv). E02 uses FX07-style inert controls. These observations supersede no original PRD, approval or planning snapshot.

- [Audit format and decision proposal](policy.md)
- [Threat controls and reproduction](lab.md)
- [Lab digest index](evidence/index.json), [screening log](evidence/screen.json) and [process and marker probes](evidence/probe.json)
- [QA record](../../../harness/code_review/prompt-06.md)
