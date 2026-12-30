# R01 · Revit discovery notes · 30 December 2026 UTC

**Programme A, metadata only. Both routes NOT_RUN.** Revit 2025 is a documentation example. The operator must establish the actual edition, year, update, internal build and exporter implementation. No evidence here establishes an installed build, operator entitlement, permission, product support or validated compatibility.

## R01-IFC

Autodesk's [25.4.40 release](https://github.com/Autodesk/revit-ifc/releases/tag/IFC_v25.4.40) for Revit 2025 was published on 14 January 2026 and mentions IFC4.3 Reference View exchange requirements. Its tag resolved to commit `0ecee2f3523c7295279fe68609c36dcd15c65675`. The [project overview](https://github.com/Autodesk/revit-ifc/blob/0ecee2f3523c7295279fe68609c36dcd15c65675/README.md) describes how the separately installed version overrides the bundled implementation. The release number cannot identify a workstation's Revit build.

Ask the operator to identify the loaded implementation and provide the restricted reference to build evidence for each component. The [configuration source](https://github.com/Autodesk/revit-ifc/blob/0ecee2f3523c7295279fe68609c36dcd15c65675/Source/IFCExporterUIOverride/IFCExportConfiguration.cs#L64-L389) distinguishes view filtering from active-view geometry. Capture both, the view ID, phase, schema, exchange requirement, packaging, property sets and mappings, quantity settings, category exclusions, linked models, site and coordinate basis, elevation, tessellation and GUID storage. Preserve a digest of the exact settings and external mapping inventory. Confirm the loaded configuration with the operator because source initializers may differ from the selected preset.

## R01-FBX and host checks

The [Autodesk Help entry point](https://help.autodesk.com/view/RVT/2025/ENU/) returned HTTP 403 through this network. **First-party FBX confirmation remains pending.** The public third-party XML documentation mirror in record E provides leads only. Reconfirm against installed Help and the actual export UI, recording the versioned vendor topic and independent witness reference.

- Distinguish the primary year from the internal application build (E, lines 261412–261422). Check FBX module availability on that workstation, even with an active Revit seat (202516–202524).
- For the API route, confirm a nonempty 3D view selection, an existing permitted destination and a success record per view. The FBX overload can report failure after partial output (269530–269547). Record the specific view, visibility, clipping, linked files, level of detail, boundary edges and companion handling. The option descriptions (279379–279403) and the export overload's warning about unused options warrant checking effective behavior separately from requested values. Do not infer file variant or preserved camera binding from a UI label.
- For an IFC automation route, verify the transaction and document-state restrictions in local documentation (267915 onward). Use only a separately approved disposable copy in any later trial. No project access, plugin installation or export is required for this metadata review.

## Evidence limits

[Source snapshots](sources.csv) list requested URLs, response lengths and SHA-256 of consulted response bodies. A and B are mutable GitHub API responses. C through E reference commits. Recheck findings on build changes. No vendor code, SDK, binaries or documentation payloads are distributed here. Missing documentation or local access leaves the route unresolved under the [access rules](../../../docs/stage-0/access.md).
