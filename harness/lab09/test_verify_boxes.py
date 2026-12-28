import unittest

if __package__:
    from .verify_boxes import verify_job
else:
    from verify_boxes import verify_job


class VerifyBoxes(unittest.TestCase):
    def setUp(self):
        self.job = dict(
            boxes=[dict(id="roof", center=[1, 2, 3], size=[2, 4, 6])],
            camera=dict(eye=[0, -2, 1], target=[0, 0, 1], fov=60),
        )
        self.result = dict(
            bounds={"roof": [[0, 0, 0], [2, 4, 6]]},
            sensor=[[1, 0, 0, 0], [0, 0, -1, -2], [0, 1, 0, 1], [0, 0, 0, 1]],
            fov=60,
        )

    def check_status(self, bounds, camera, engine="cycles"):
        report = verify_job(self.job, self.result, engine)
        self.assertEqual(report["bounds_status"], bounds)
        self.assertEqual(report["camera_status"], camera)
        self.assertEqual(report["lab08"], "NOT_RUN")
        self.assertEqual(report["eligibility"], "BLOCKED")
        return report["baseline_sha256"]

    def test_sensor_conventions(self):
        baseline = self.check_status("MATCH", "MATCH")
        self.check_status("MATCH", "DIFFERENT", "mitsuba")
        self.result["sensor"][0][0] = -1
        self.result["sensor"][1][2] = 1
        self.assertEqual(baseline, self.check_status("MATCH", "MATCH", "mitsuba"))
        self.job["camera"]["eye"][1] = -3
        self.assertNotEqual(
            baseline, self.check_status("MATCH", "DIFFERENT", "mitsuba")
        )

    def test_geometry_only(self):
        self.result["bounds"]["roof"][0][1] += 0.01
        self.check_status("DIFFERENT", "MATCH")
        del self.result["bounds"]["roof"]
        self.check_status("DIFFERENT", "MATCH")
        del self.result["bounds"]
        self.check_status("BLOCKED", "MATCH")

    def test_duplicate_and_invalid(self):
        self.job["boxes"] *= 2
        self.check_status("BLOCKED", "MATCH")
        self.result["sensor"][1][2] = float("nan")
        self.check_status("BLOCKED", "BLOCKED")

    def test_camera_only(self):
        self.result["fov"] = 60.1
        self.check_status("MATCH", "DIFFERENT")
        del self.result["fov"]
        self.check_status("MATCH", "BLOCKED")

    def test_unknown(self):
        self.check_status("BLOCKED", "BLOCKED", "unknown")
        self.result["bounds"]["roof"][1][1] = float("inf")
        self.check_status("BLOCKED", "MATCH")
        self.job["camera"]["target"] = self.job["camera"]["eye"]
        self.check_status("BLOCKED", "BLOCKED")
