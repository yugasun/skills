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
        html = self.render({"error": "playwright_unavailable"})
        self.assertIn("检测未完成", html)
        self.assertIn("playwright_unavailable", html)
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
        html = self.render({"error": "playwright_unavailable", "claude_code_path": {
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
            "egress": {"ip": {"family": "IPv4"}}, "history": {"exit_changes": 5}}})
        account = html.split('id="account-risk"', 1)[1].split('</section>', 1)[0]
        self.assertIn('缺少官方账号证据', account)
        self.assertNotIn('Claude 封号风险评分', html)
        panel = html.split('id="network-health"', 1)[1].split('</section>', 1)[0]
        self.assertIn('0 项 / 已检测 4 项', panel)
        self.assertIn('100 / 100', panel)
        self.assertIn('不是封号概率', panel)

    def test_account_risk_environment_flags_and_missing_checks_stay_distinct(self):
        renderer = runpy.run_path(str(SCRIPTS / 'claude_html_report.py'))
        assess = renderer['account_risk_review']
        result = assess({'security': {'abuse': '有记录'}, 'dns': {'site_verdict': '未检测到泄露'},
                         'webrtc': {'deep_check': {'outcome': 'possible_path_difference'}}})
        self.assertEqual(result['account_risk'], 'unknown')
        self.assertEqual((result['flagged'], result['observed'], result['total']), (2, 2, 4))
        self.assertEqual(result['health_score'], 0)
        partial = assess({'security': {'abuse': '无记录'}, 'webrtc': {'deep_check': {'outcome': 'possible_path_difference'}}})
        self.assertEqual((partial['health_score'], partial['observed']), (50, 2))
        self.assertIsNone(assess({})['health_score'])
        html = self.render({'account_risk_review': partial})
        self.assertIn('部分检测评分', html)
        self.assertIn('50 / 100', html)
        html = self.render({'error': 'playwright_unavailable'})
        panel = html.split('id="network-health"', 1)[1].split('</section>', 1)[0]
        self.assertIn('暂无评分', panel)
        self.assertIn('未取得检测证据', panel)
        self.assertNotIn('0 项 / 已检测', panel)

    def test_isolated_history_discloses_scope_and_insufficient_samples(self):
        html = self.render({"observation": {"history": {"scope": "isolated_session", "entries": [{"ip": {"family": "IPv4"}}]}}})
        self.assertIn("仅本次独立无头会话，不读取用户浏览器历史", html)
        self.assertIn("记录不足", html)
        self.assertIn("不代表实际用户浏览器的配置或指纹", html)

    def test_simple_report_preserves_incomplete_and_failed_states(self):
        obs = {"security": {"abuse": "无记录"},
               "dns": {"site_verdict": "未检测到泄露", "ip": {"family": "IPv4"}},
               "webrtc": {"deep_check": {"outcome": "matched_https_egress"}}}
        obs["egress"] = {"ip": {"family": "IPv4"}}
        healthy = self.render({"observation": obs})
        self.assertIn('id="view-simple" checked', healthy)
        simple = healthy.split('<div class="simple-view">', 1)[1]
        self.assertIn("已检测的网络项目未发现异常", simple)
        self.assertIn("不代表 Claude 账号状态", simple)
        self.assertIn("本次未确认需要修复", simple)
        failed = self.render({"observation": obs, "claude_code_path": {"installed": True, "probe": {"state": "failed"}}})
        simple = failed.split('<div class="simple-view">', 1)[1]
        self.assertIn("有检测项需要关注", simple)
        self.assertIn("测试请求失败", simple)
        missing = self.render({"error": "playwright_unavailable"}).split('<div class="simple-view">', 1)[1]
        self.assertIn("部分检测尚未完成", missing)
        self.assertIn("暂无评分", missing)
        self.assertNotIn("本次未发现异常", missing)

    def test_simple_report_explains_partial_score_and_local_connection_failure(self):
        html = self.render({"observation": {"security": {"abuse": "无记录"}},
                            "claude_code_path": {"installed": True, "loopback_tcp": "unreachable",
                                                 "probe": {"state": "not_requested"}}})
        simple = html.split('<div class="simple-view">', 1)[1]
        self.assertIn("部分检测评分", simple)
        self.assertIn("本地网关连接失败", simple)
        self.assertIn("有检测项需要关注", simple)
        self.assertIn("已检测 1/4 项", simple)
        self.assertIn('for="view-detail"', simple)
        self.assertNotIn("已检测的网络项目未发现异常", simple)

    def test_ipv6_observation_is_review_not_confirmed_failure_or_account_risk(self):
        assess = runpy.run_path(str(SCRIPTS / 'claude_html_report.py'))['account_risk_review']
        obs = {"security": {"abuse": "无记录"}, "dns": {"site_verdict": "未检测到泄露", "ip": {"family": "IPv4"}},
               "webrtc": {"deep_check": {"outcome": "matched_https_egress"}}, "egress": {"ip": {"family": "IPv6"}}}
        result = assess(obs)
        self.assertEqual((result['health_score'], result['flagged'], result['observed']), (75, 1, 4))
        self.assertEqual(result['account_risk'], 'unknown')
        html = self.render({'observation': obs})
        self.assertIn('IPv6 本身不是故障', html)
        self.assertIn('75 / 100', html)
        self.assertIn('兼容性复核', html)
        self.assertEqual(assess({})['signals']['address_family'], 'unknown')

    def test_followup_distinguishes_observation_from_failed_local_connection(self):
        assess = runpy.run_path(str(SCRIPTS / 'claude_html_report.py'))
        obs = {"security": {"abuse": "无记录"}, "dns": {"site_verdict": "未检测到泄露", "ip": {"family": "IPv4"}},
               "webrtc": {"deep_check": {"outcome": "matched_https_egress"}}, "egress": {"ip": {"family": "IPv6"}}}
        report = {"observation": obs, "claude_code_path": {"installed": True, "loopback_tcp": "reachable"}}
        review = assess['account_risk_review'](obs)
        followup = assess['next_step'](report, review)
        self.assertEqual(followup['action'], 'review')
        self.assertEqual([item['id'] for item in followup['items']], ['E01'])
        simple = self.render(report).split('<div class="simple-view">', 1)[1]
        self.assertIn('一键复核', simple)
        self.assertNotIn('一键修复', simple)
        report['claude_code_path']['loopback_tcp'] = 'unreachable'
        followup = assess['next_step'](report, review)
        self.assertEqual(followup['action'], 'diagnose')
        self.assertEqual(followup['items'][0]['id'], 'C01')
        simple = self.render(report).split('<div class="simple-view">', 1)[1]
        self.assertIn('一键排查', simple)
        self.assertIn('确认修复方案', simple)

    def test_followup_missing_evidence_and_clean_results(self):
        module = runpy.run_path(str(SCRIPTS / 'claude_html_report.py'))
        followup, assess = module['next_step'], module['account_risk_review']
        self.assertEqual(followup({'error': 'playwright_unavailable'}, assess(None))['action'], 'review')
        obs = {"security": {"abuse": "无记录"}, "dns": {"site_verdict": "未检测到泄露", "ip": {"family": "IPv4"}},
               "webrtc": {"deep_check": {"outcome": "matched_https_egress"}}, "egress": {"ip": {"family": "IPv4"}}}
        self.assertEqual(followup({'observation': obs}, assess(obs))['action'], 'none')
        report = {'observation': obs, 'claude_code_path': {'probe': {'state': 'failed'}}}
        self.assertEqual(followup(report, assess(obs))['action'], 'diagnose')
