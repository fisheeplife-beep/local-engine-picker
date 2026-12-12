import unittest

from local_engine_picker.detect import (
    infer_sm_from_gpu_name,
    infer_vendor_from_name,
    normalize_arch,
    normalize_os,
    profile_from_flags,
)
from local_engine_picker.recommend import recommend


class NormalizeTests(unittest.TestCase):
    def test_os(self):
        self.assertEqual(normalize_os("Windows"), "windows")
        self.assertEqual(normalize_os("darwin"), "macos")
        self.assertEqual(normalize_os("linux"), "linux")

    def test_arch(self):
        self.assertEqual(normalize_arch("AMD64"), "x86_64")
        self.assertEqual(normalize_arch("aarch64"), "arm64")

    def test_vendor_and_sm(self):
        self.assertEqual(infer_vendor_from_name("NVIDIA GeForce RTX 5060 Ti"), "nvidia")
        self.assertEqual(infer_sm_from_gpu_name("RTX 5060 Ti"), "120")
        self.assertEqual(infer_sm_from_gpu_name("GeForce RTX 4090"), "89")


class Recommend5060TiTests(unittest.TestCase):
    def setUp(self):
        self.profile = profile_from_flags(
            os_flag="windows",
            arch_flag="x86_64",
            gpu="RTX 5060 Ti",
            vendor="nvidia",
            vram=16,
            sm=None,
            auto=False,
        )

    def test_profile(self):
        self.assertEqual(self.profile.os, "windows")
        self.assertEqual(self.profile.gpu_vendor, "nvidia")
        self.assertEqual(self.profile.sm, "120")
        self.assertEqual(self.profile.vram_gb, 16)

    def test_fits(self):
        by_id = {a.engine_id: a for a in recommend(self.profile)}
        self.assertEqual(by_id["basalt"].fit, "fit")
        self.assertEqual(by_id["magnitude"].fit, "fit")
        self.assertEqual(by_id["tensorfold"].fit, "fit")
        self.assertEqual(by_id["strata"].fit, "fit")
        self.assertIn("0.3.28", by_id["magnitude"].pin)
        self.assertEqual(by_id["basalt"].pin, "v0.7.3")
        self.assertFalse(by_id["basalt"].gpu_verified)
        self.assertFalse(by_id["magnitude"].gpu_verified)
        # Magnitude should warn about npm
        self.assertTrue(any("npm" in s.lower() for s in by_id["magnitude"].stale))
        # TensorFold should mention -Dsm=120
        blob = by_id["tensorfold"].install + " ".join(by_id["tensorfold"].reasons)
        self.assertIn("120", blob)
        self.assertIn("89", " ".join(by_id["tensorfold"].stale) + blob)


class RecommendNegativeTests(unittest.TestCase):
    def test_basalt_rejects_macos(self):
        profile = profile_from_flags(
            os_flag="macos",
            arch_flag="arm64",
            gpu="Apple M4",
            vendor="apple",
            vram=None,
            sm=None,
            auto=False,
        )
        by_id = {a.engine_id: a for a in recommend(profile)}
        self.assertEqual(by_id["basalt"].fit, "no_fit")
        self.assertEqual(by_id["magnitude"].fit, "fit")

    def test_basalt_rejects_ada(self):
        profile = profile_from_flags(
            os_flag="windows",
            arch_flag="x86_64",
            gpu="RTX 4090",
            vendor="nvidia",
            vram=24,
            sm=None,
            auto=False,
        )
        by_id = {a.engine_id: a for a in recommend(profile)}
        self.assertEqual(by_id["basalt"].fit, "no_fit")
        self.assertEqual(by_id["magnitude"].fit, "fit")

    def test_strata_marks_official_zh(self):
        profile = profile_from_flags(
            os_flag="linux",
            arch_flag="x86_64",
            gpu="RTX 5060 Ti",
            vendor=None,
            vram=16,
            sm=None,
            auto=False,
        )
        by_id = {a.engine_id: a for a in recommend(profile)}
        self.assertTrue(by_id["strata"].official_zh_docs)


if __name__ == "__main__":
    unittest.main()
