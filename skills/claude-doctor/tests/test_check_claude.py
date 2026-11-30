import json
import runpy
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_claude.py"


class CheckClaudeEnvironmentTests(unittest.TestCase):
    def setUp(self):
        runner = runpy.run_path(str(SCRIPT))
        self.project = runner.get("project_report")
        self.assertIsNotNone(self.project, "The browser evidence projection is missing")

    def test_describes_current_exit_and_masks_browser_identifiers(self):
        report = self.project(
            {"egress_link": "/ip/2001%3Adb8%3Aabcd%3A1%3A%3A12", "score": "84", "grade": "纯净"},
            {
                "IP 属性": "机房IP (Business)",
                "DNS 出口": "198.51.100.42",
                "dns_status": "未检测到泄露",
                "udp_status": "可能泄露",
                "UDP 出口": "203.0.113.99 异常",
                "时区": "时区一致 Asia/Tokyo (UTC+9)",
                "Canvas 指纹": "A1234567",
                "WebGL 指纹": "B1234567",
                "Tor": "未检测到",
            },
            [
                {"time": "11-27 12:46 (当前)", "link": "/ip/2001%3Adb8%3Aabcd%3A1%3A%3A12", "city": "Tokyo"},
                {"time": "11-27 12:30", "link": "/ip/2001%3Adb8%3Aabcd%3A1%3A%3A14", "city": "Tokyo"},
            ],
            {"countryCode": "jp", "registered_country_code": "us", "is_public_service": False},
        )

        self.assertEqual(report["egress"]["ip"], {"family": "IPv6", "prefix": "2001:db8:…"})
        self.assertEqual(report["reputation"], {"score": 84, "label": "纯净"})
        self.assertEqual(report["attributes"]["type"], "机房IP (Business)")
        self.assertEqual(report["attributes"]["origin"]["classification"], "broadcast")
        self.assertEqual(report["dns"]["ip"], {"family": "IPv4", "prefix": "198.51.x.x"})
        self.assertEqual(report["webrtc"]["comparison"], "different_address_families")
        self.assertEqual(report["device"]["canvas"], "A123…")
        self.assertEqual(report["security"]["tor"], "未检测到")
        self.assertEqual(report["history"]["exit_changes"], 1)
        self.assertTrue(report["history"]["entries"][0]["matches_current_egress"])
        self.assertFalse(report["history"]["entries"][1]["matches_current_egress"])
        serialized = json.dumps(report)
        for secret in ("198.51.100.42", "203.0.113.99", "A1234567", "B1234567", "abcd", "/ip/"):
            self.assertNotIn(secret, serialized)

    def test_missing_or_inconclusive_site_evidence_stays_unknown(self):
        report = self.project(
            {"egress_link": "https://example.test/ip/198.51.100.42", "score": "—", "grade": "无数据", "history_empty": True},
            {"dns_status": "DNS 加密或未暴露出口", "udp_status": "WebRTC 已禁用或无泄露", "Canvas 指纹": "未知"},
            [],
            {"countryCode": "jp", "registered_country_code": "jp", "is_public_service": True},
        )

        self.assertIsNone(report["egress"]["ip"])
        self.assertIsNone(report["reputation"]["score"])
        self.assertEqual(report["attributes"]["origin"]["classification"], "unknown")
        self.assertIsNone(report["dns"]["ip"])
        self.assertIsNone(report["webrtc"]["comparison"])
        self.assertIsNone(report["device"]["canvas"])
        self.assertEqual(report["history"]["state"], "empty")

    def test_native_classification_is_independent_of_residential_status(self):
        result = self.project({}, {"IP 属性": "家庭住宅IP"}, [], {"countryCode": "JP", "registered_country_code": "jp"})
        self.assertEqual(result["attributes"]["type"], "家庭住宅IP")
        self.assertEqual(result["attributes"]["origin"]["classification"], "native")
        self.assertEqual(result["history"]["state"], "unavailable")

    def test_deep_check_matches_ipv4_without_comparing_it_to_claude_ipv6(self):
        assess = self.project.__globals__.get("assess_webrtc")
        self.assertIsNotNone(assess, "The deep WebRTC comparison is missing")
        result = assess(
            {"egress_link": "/ip/2606%3A4700%3A%3A1111", "domestic_link": "/ip/8.8.8.8", "cloudflare_link": "/ip/1.1.1.1"},
            [{"ip": "1.1.1.1", "type": "公网 (STUN)", "geo": "Japan Tokyo"}],
        )
        self.assertEqual(result["outcome"], "matched_https_egress")
        self.assertEqual(result["candidates"][0]["comparison"], "matches_cloudflare_https")
        self.assertEqual(result["candidates"][0]["ip"], {"family": "IPv4", "prefix": "1.1.x.x"})
        self.assertNotIn("1.1.1.1", json.dumps(result))

    def test_deep_check_flags_domestic_match_instead_of_trusting_site_verdict(self):
        assess = self.project.__globals__.get("assess_webrtc")
        self.assertIsNotNone(assess, "The deep WebRTC comparison is missing")
        result = assess(
            {"egress_link": "/ip/2606%3A4700%3A%3A1111", "domestic_link": "/ip/8.8.8.8", "cloudflare_link": "/ip/1.1.1.1"},
            [
                {"ip": "1.1.1.1", "type": "公网 (STUN)"},
                {"ip": "8.8.8.8", "type": "公网 (STUN)"},
            ],
        )
        self.assertEqual(result["outcome"], "possible_path_difference")
        self.assertEqual(result["candidates"][1]["comparison"], "matches_domestic_exit")

    def test_deep_check_does_not_treat_missing_baselines_or_candidates_as_safe(self):
        assess = self.project.__globals__.get("assess_webrtc")
        self.assertIsNotNone(assess, "The deep WebRTC comparison is missing")
        ipv6 = {"ip": "2606:4700::1111", "type": "公网 (STUN)"}
        private = {"ip": "192.168.1.2", "type": "本地"}
        baseline = {"cloudflare_link": "/ip/1.1.1.1"}
        self.assertEqual(assess(baseline, [ipv6])["outcome"], "inconclusive")
        self.assertEqual(assess(baseline, [private])["outcome"], "no_public_stun_candidate")
        self.assertEqual(assess({**baseline, "domestic_link": "/ip/1.1.1.1"}, [
            {"ip": "1.1.1.1", "type": "公网 (STUN)"},
        ])["outcome"], "inconclusive")

    def test_single_history_record_is_not_evidence_of_exit_stability(self):
        result = self.project({"egress_link": "/ip/198.51.100.42"}, {},
                              [{"link": "/ip/198.51.100.42"}], {})
        self.assertEqual(result["history"]["state"], "observed")
        self.assertIsNone(result["history"]["exit_changes"])
