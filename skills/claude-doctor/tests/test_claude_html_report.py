import runpy
import unittest
from pathlib import Path


SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


class ClaudeHtmlReportTests(unittest.TestCase):
    def render(self, report):
        renderer = SCRIPTS / "claude_html_report.py"
        self.assertTrue(renderer.is_file(), "HTML report renderer is missing")
        return runpy.run_path(str(renderer))["render_html"](report)

    def test_report_preserves_deep_result_and_escapes_external_text(self):
        html = self.render({"observation": {
            "reputation": {"score": 0, "label": "<script>example</script>"},
            "webrtc": {"site_verdict": "可能泄露", "deep_check": {
                "outcome": "matched_https_egress",
                "candidates": [{"comparison": "matches_cloudflare_https", "ip": {"family": "IPv4", "prefix": "1.1.x.x"}}],
            }},
            "history": {"state": "observed", "exit_changes": 0, "entries": [
                {"time": "11-27 12:46", "matches_current_egress": False},
            ]},
        }})
        self.assertTrue(html.startswith("<!doctype html>"))
        self.assertIn("未发现出口差异", html)
        self.assertIn("可能泄露", html)
        self.assertIn("1.1.x.x", html)
        self.assertIn("0 / 100", html)
        self.assertIn("0 次", html)
        self.assertIn("不一致", html)
        self.assertIn("&lt;script&gt;example&lt;/script&gt;", html)
        self.assertNotIn("<script>", html)

    def test_failed_collection_has_no_positive_leak_conclusion(self):
        html = self.render({"error": "bsk_unavailable"})
        self.assertIn("检测未完成", html)
        self.assertIn("bsk_unavailable", html)
        self.assertNotIn("未发现出口差异", html)

    def test_observed_ipv6_and_browser_history_only_trigger_review(self):
        html = self.render({"observation": {
            "egress": {"ip": {"family": "IPv6", "prefix": "2001:db8:…"}},
            "webrtc": {"site_verdict": "可能泄露", "deep_check": {"outcome": "matched_https_egress"}},
            "history": {"exit_changes": 5},
        }})
        self.assertIn("本次没有确认需要修复的配置", html)
        self.assertIn("claudecode.html#ipv6", html)
        self.assertIn("claudecode.html#ip-stable", html)
        self.assertIn("初筛提示，复核未发现差异", html)
        self.assertNotIn("claudecode.html#tcp", html)

    def test_dns_and_udp_path_flags_link_to_different_checks(self):
        html = self.render({"observation": {
            "dns": {"site_verdict": "可能泄露", "ip": {"family": "IPv4", "prefix": "1.1.x.x"}},
            "webrtc": {"deep_check": {"outcome": "possible_path_difference", "candidates": [
                {"comparison": "matches_domestic_exit"},
            ]}},
        }})
        for fragment in ("#dns", "#tcp", "Chrome 安全 DNS", "UDP / STUN 路由", "与国内 HTTPS 出口完整地址一致"):
            self.assertIn(fragment, html)
        self.assertIn('href="#configuration"', html)
        self.assertIn("本次没有确认需要修复的配置", html)

    def test_top_lists_only_findings_and_links_to_advice_after_history(self):
        html = self.render({"observation": {
            "egress": {"ip": {"family": "IPv6", "prefix": "2001:db8:…"}},
            "webrtc": {"deep_check": {"outcome": "matched_https_egress"}},
        }})
        top, evidence = html.split('id="claude-exit"', 1)
        self.assertIn('id="attention-title"', top)
        self.assertIn('href="#config-E01"', top)
        self.assertNotIn("未发现出口差异", top)
        self.assertNotIn("验证方法", top)
        self.assertLess(evidence.index('id="history"'), evidence.index('id="configuration"'))
        self.assertIn('id="config-E01"', evidence)
        self.assertIn("验证方法", evidence)

    def test_clean_deep_check_does_not_create_a_top_attention_panel(self):
        html = self.render({"observation": {"webrtc": {"deep_check": {"outcome": "matched_https_egress"}}}})
        self.assertNotIn('id="attention-title"', html)
        self.assertIn("未发现出口差异", html)

    def test_code_path_is_independent_of_browser_and_public_egress_is_unknown(self):
        html = self.render({"error": "bsk_unavailable", "claude_code_path": {
            "installed": True, "configured_endpoint": {"kind": "loopback", "family": "IPv4", "port": 3425},
            "loopback_tcp": "reachable", "probe": {"state": "completed", "cli_connections": [{"family": "IPv4", "kind": "loopback"}],
            "gateway_traffic": [{"family": "IPv4", "kind": "benchmark_range", "interface": "tunnel", "bytes": 10}]},
        }})
        for fragment in ('id="code-path"', '本地回环网关', 'IPv4', '3425', 'Fake-IP', 'TUN', '最终公网出口', '未确认', '可能含其他请求'):
            self.assertIn(fragment, html)

    def test_domain_retest_shows_masked_source_and_separate_times(self):
        html = self.render({"claude_code_path": {"installed": True, "probe": {"state": "completed",
            "same_domain_retest": {"state": "observed", "host": "chatgpt.com",
                "request_time": "2026-11-27T16:17:47+09:00", "trace_time": "2026-11-27T18:30:00+09:00",
                "ip": {"family": "IPv6", "prefix": "2407:cdc0:…", "location": "JP", "edge": "NRT"}}}}})
        for fragment in ("同域公网出口复测", "chatgpt.com", "2407:cdc0:…", "IPv6", "16:17:47", "18:30:00", "NRT", "此结果不是原模型请求的源地址", "最终公网出口", "未确认"):
            self.assertIn(fragment, html)

    def test_account_risk_unknown_even_when_environment_checks_are_normal(self):
        html = self.render({"observation": {"reputation": {"score": 100},
            "security": {"abuse": "无记录"}, "dns": {"site_verdict": "未检测到泄露", "ip": {"family": "IPv4"}},
            "webrtc": {"deep_check": {"outcome": "matched_https_egress"}},
            "egress": {"ip": {"family": "IPv6"}}, "history": {"exit_changes": 5}}})
        panel = html.split('id="account-risk"', 1)[1].split('</section>', 1)[0]
        self.assertIn('无法评估', panel)
        self.assertIn('0 项 / 已检测 3 项', panel)
        self.assertIn('不是封号概率', panel)

    def test_account_risk_environment_flags_and_missing_checks_stay_distinct(self):
        renderer = runpy.run_path(str(SCRIPTS / 'claude_html_report.py'))
        assess = renderer['account_risk_review']
        result = assess({'security': {'abuse': '有记录'}, 'dns': {'site_verdict': '未检测到泄露'},
                         'webrtc': {'deep_check': {'outcome': 'possible_path_difference'}}})
        self.assertEqual(result['account_risk'], 'unknown')
        self.assertEqual((result['flagged'], result['observed'], result['total']), (2, 2, 3))
        html = self.render({'error': 'bsk_unavailable'})
        panel = html.split('id="account-risk"', 1)[1].split('</section>', 1)[0]
        self.assertIn('未取得检测证据', panel)
        self.assertNotIn('0 项 / 已检测', panel)
