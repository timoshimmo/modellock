"""Fictitious metadata only, with no connection to real rights or installed versions."""

from copy import deepcopy
from datetime import date
from unittest import TestCase

from harness.r4.rights.packet import ROUTES, SCOPE, binding, reconcile


def example(route="R07-FBX", family="FX01"):
    app, fmt = ROUTES[route]

    def asset(key, char):
        return dict(
            id=key,
            sha256=char * 64,
            bytes=12,
            origin="generated",
            permissionRef=key,
            permittedUses=SCOPE,
            expiryOrReview="2026-10-01",
        )

    fixture = dict(
        instance="test-1",
        request=f"{family}-{route}",
        operator="tester",
        reviewer="qa",
        application=app,
        build="fake-1",
        format=fmt,
        variant="example-1",
        pathway="Plugin/Extension",
        steps=[
            dict(
                tool="writer", version="1", settingsRef="setting-1", licenceRef="export"
            )
        ],
        primary=asset("exported", "a"),
        companions=[asset("source", "b"), asset("chart", "c")],
        complexity="one",
        geometry="box",
        unitsAxes="m Z up",
        identityHierarchy="flat",
        materialsTextures="chart",
        cameras="none",
        lossesOrMissing="synthetic example with no cameras",
        oracleRef="box-1",
        experiments=["E01"],
    )
    packet = dict(
        fixture=fixture,
        environment=dict(
            os="test-1",
            station="test-2",
            importer="reader",
            importerBuild="1",
            profile="lab-1",
            appLicence="app",
            importLicence="reader",
            sourceId="source",
        ),
    )
    grants = {
        key: {
            "ref": ref,
            "scope": SCOPE,
            "current": True,
            "packet": binding(packet),
            "from": "2026-01-01",
            "until": "2027-01-01",
        }
        for key, ref in {
            "author": "app",
            "step:0": "export",
            "import": "reader",
            "file:source": "source",
            "file:chart": "chart",
            "file:exported": "exported",
        }.items()
    }
    return packet, dict(
        expected=deepcopy(packet),
        grants=grants,
        today=date(2026, 1, 1),
        observed={
            "exported": (12, "a" * 64),
            "source": (12, "b" * 64),
            "chart": (12, "c" * 64),
        },
    )


class PacketTests(TestCase):
    def test_register(self):
        self.assertEqual(
            set(ROUTES),
            {f"R{i:02}-{fmt}" for i in range(1, 10) for fmt in ("IFC", "FBX")},
        )
        for route in ROUTES:
            for family in ("FX01", "FX02"):
                p, ctx = example(route, family)
                self.assertEqual(reconcile(p, **ctx), "REVIEW_ONLY")

    def test_entitlements_and_permissions(self):
        for key in example()[1]["grants"]:
            for change in (
                {"current": 1},
                {"current": False},
                {"ref": "wrong"},
                {"scope": "publish"},
                {"until": "2026-01-01"},
                {"from": "2026-01-02"},
                {"until": "no date"},
            ):
                p, ctx = example()
                ctx["grants"][key].update(change)
                with self.assertRaises(ValueError):
                    reconcile(p, **ctx)
            p, ctx = example()
            del ctx["grants"][key]
            with self.assertRaisesRegex(ValueError, "GRANT_SET"):
                reconcile(p, **ctx)

    def test_forged_inventory(self):
        for key, val in (
            ("build", "2"),
            ("application", "other"),
            ("reviewer", "TESTER"),
            ("request", "FX03-LAB"),
            ("pathway", "unknown"),
        ):
            p, ctx = example()
            p["fixture"][key] = val
            with self.assertRaises(ValueError):
                reconcile(p, **ctx)
            ctx["expected"] = deepcopy(p)
            with self.assertRaises(ValueError):
                reconcile(p, **ctx)

    def test_stale_chain(self):
        p, ctx = example()
        p["environment"]["importerBuild"] = "2"
        with self.assertRaisesRegex(ValueError, "STALE_INVENTORY"):
            reconcile(p, **ctx)
        p, ctx = example()
        p["fixture"]["steps"][0]["settingsRef"] = "other"
        with self.assertRaisesRegex(ValueError, "STALE_INVENTORY"):
            reconcile(p, **ctx)

    def test_assets(self):
        for key, value in (
            ("chart", (12, "d" * 64)),
            ("source", (13, "b" * 64)),
            ("extra", (1, "x")),
        ):
            p, ctx = example()
            ctx["observed"][key] = value
            with self.assertRaisesRegex(ValueError, "BYTE_INVENTORY"):
                reconcile(p, **ctx)
        p, ctx = example()
        ctx["today"] = date(2026, 10, 1)
        with self.assertRaisesRegex(ValueError, "FILE_SCOPE"):
            reconcile(p, **ctx)
        p["fixture"]["companions"][0]["id"] = "chart"
        ctx["expected"] = deepcopy(p)
        ctx["today"] = date(2026, 1, 1)
        with self.assertRaisesRegex(ValueError, "FILE_ID"):
            reconcile(p, **ctx)

    def test_rebound_placeholders(self):
        for path in (
            ("instance",),
            ("oracleRef",),
            ("geometry",),
            ("lossesOrMissing",),
            ("primary", "origin"),
            ("companions", 0, "origin"),
            ("companions", 1, "origin"),
        ):
            with self.subTest(path=path):
                p, ctx = example()
                target = p["fixture"]
                for key in path[:-1]:
                    target = target[key]
                target[path[-1]] = "PENDING"
                ctx["expected"] = deepcopy(p)
                for grant in ctx["grants"].values():
                    grant["packet"] = binding(p)
                with self.assertRaisesRegex(ValueError, "IDENTITY|ORIGIN"):
                    reconcile(p, **ctx)
