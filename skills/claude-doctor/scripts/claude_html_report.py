"""Render sanitized diagnostic observations as a standalone HTML document."""

from html import escape


STYLE = """/* Hallmark · shape: app screen · redesign: full · genre: atmospheric · theme: Refract · refract: glass/pool · modes: light+dark · nav: report anchors · footer: source ledger · job: diagnose · signature: egress trace */
/* Hallmark · pre-emit critique: P4 H5 E4 S4 R4 V4 · weakest: specificity; real addresses and the measured score replace decorative diagnostics. */
:root {
  color-scheme: light dark;
  --paper: light-dark(#eef5f8, #101925); --surface: light-dark(#f9fcfd, #182637);
  --ink: light-dark(#142c3d, #e2f2f7); --muted: light-dark(#476376, #a7bfce);
  --rule: light-dark(#b9d1de, #3b5468); --accent: light-dark(#086482, #8eddF1);
  --accent-bg: light-dark(#dceef4, #203e52); --accent-strong: light-dark(#187e9e, #63bdd5);
  --good: light-dark(#15594c, #a7e5d0); --good-bg: light-dark(#e3f4ee, #21423e);
  --warn: light-dark(#733d11, #f9d39b); --warn-bg: light-dark(#fff0d9, #493624);
  --unknown: light-dark(#40566d, #c1d1df); --unknown-bg: light-dark(#e4edf3, #26394a);
  --lead-paper: light-dark(#e3f0f6, #1b3348); --edge: light-dark(#f6fbfd, #38556b);
  --shadow: light-dark(#286d8e17, #10192500);
  --body: system-ui, -apple-system, "PingFang SC", "Microsoft YaHei", sans-serif;
  --mono: ui-monospace, SFMono-Regular, Consolas, monospace;
  --gap: 1rem; --radius: .65rem;
}
@media screen {
  :root:has(#theme-light:checked) { color-scheme: light; }
  :root:has(#theme-dark:checked) { color-scheme: dark; }
}
* { box-sizing: border-box; }
html, body { overflow-x: clip; }
body { margin: 0; color: var(--ink); background: var(--paper); font: 16px/1.55 var(--body); }
main { max-width: 1120px; width: calc(100% - 2rem); margin-inline: auto; padding-block: 1.25rem 3rem; }
.toolbar, .toolbar nav { display: flex; align-items: center; flex-wrap: wrap; }
.toolbar { justify-content: space-between; gap: .5rem 1rem; border-block-end: 1px solid var(--rule); padding-block-end: .8rem; }
.toolbar nav { gap: .35rem .9rem; font-size: .84rem; }
.toolbar nav a { color: var(--muted); text-decoration: none; padding: .4rem .2rem; }
.toolbar nav a:first-child { color: var(--ink); font-weight: 700; }
.toolbar nav a:hover { color: var(--accent); text-decoration: underline; }
.toolbar nav .jump { background: var(--accent-bg); color: var(--accent); border: 1px solid var(--rule); border-radius: .35rem; padding-inline: .65rem; }
.toolbar nav .jump:active { border-color: var(--accent); }
header { padding-block: clamp(1.4rem, 4vw, 2.6rem) 1rem; }
.theme-picker { display: flex; flex-wrap: wrap; gap: .15rem; border: 1px solid var(--rule); border-radius: .4rem; margin: 0; padding: .2rem; min-inline-size: 0; background: var(--surface); }
.theme-option { position: relative; cursor: pointer; }
.visually-hidden, .theme-option input { position: absolute; width: 1px; height: 1px; padding: 0; margin: -1px; overflow: clip; clip-path: inset(50%); white-space: nowrap; }
.theme-option span { display: block; padding: .25rem .52rem; border-radius: .35rem; color: var(--muted); font-size: .85rem; }
.theme-option:hover span { color: var(--accent); }
.theme-option:active span, .theme-option input:checked + span { background: var(--accent-bg); color: var(--accent); }
.theme-option input:checked + span { font-weight: 700; }
.theme-option input:focus-visible + span { outline: 2px solid var(--accent); outline-offset: 2px; }
.theme-option input:disabled + span { opacity: .6; cursor: not-allowed; }
h1, h2 { color: var(--ink); line-height: 1.23; min-width: 0; overflow-wrap: break-word; text-wrap: balance; }
h1 { font-size: clamp(1.65rem, 4.5vw, 3.15rem); margin: 0 0 .45rem; letter-spacing: -.035em; font-weight: 700; }
h2 { font-size: 1.04rem; margin: 0 0 .85rem; font-weight: 700; }
p { margin: .25rem 0; }
.meta, .note { color: var(--muted); font-size: .85rem; }
.meta { display: flex; flex-wrap: wrap; gap: .25rem 1.1rem; }
.endpoint { font-family: var(--mono); }
.meta time { font-variant-numeric: tabular-nums; }
a { color: var(--accent); text-underline-offset: .18em; }
a:hover { text-decoration-thickness: 2px; }
a:active { background: var(--accent-bg); }
a:focus-visible { outline: 2px solid var(--accent); outline-offset: 3px; }
.summary { color: var(--ink); background: var(--surface); border: 1px solid var(--rule); border-radius: var(--radius); padding: .65rem .9rem; margin-block: 0 var(--gap); }
.summary p { color: var(--ink); font-size: .86rem; margin-block-end: 0; }
.summary.attention { color: var(--warn); background: var(--warn-bg); }
.summary.neutral { color: var(--unknown); border-inline-start-color: var(--accent-strong); }
.summary h2 { font-size: .88rem; margin-block-end: 0; }
.attention-items { display: flex; flex-wrap: wrap; gap: .4rem .65rem; list-style: none; margin: .45rem 0 0; padding: 0; }
.attention-items a { text-decoration-thickness: 1px; }
.attention-items a:hover { text-decoration-thickness: 2px; }
.grid { display: grid; gap: var(--gap); margin-block-end: var(--gap); }
.three { grid-template-columns: repeat(3, minmax(0, 1fr)); }
.network { grid-template-columns: minmax(0, 1fr) minmax(0, 2fr); }
.details { grid-template-columns: minmax(0, 4fr) minmax(0, 5fr); }
.panel { min-width: 0; padding: 1.15rem; border: 1px solid var(--rule); border-radius: var(--radius); background: var(--surface); box-shadow: 0 3px 12px var(--shadow); overflow-wrap: anywhere; }
.egress-grid { grid-template-columns: minmax(0, 1.48fr) repeat(2, minmax(0, 1fr)); }
.endpoint-card { align-content: center; }
.endpoint-card:first-child { background: var(--lead-paper); border-block-start-color: var(--accent-strong); box-shadow: inset 0 1px var(--edge), 0 3px 12px var(--shadow); }
.endpoint-card h2 { font-size: .88rem; margin: 0; }
.endpoint-head { display: flex; align-items: baseline; justify-content: space-between; gap: .4rem; margin-block-end: .6rem; }
.endpoint { font-weight: 650; font-size: clamp(1.05rem, 2.9vw, 1.55rem); line-height: 1.2; margin-block: 0 .45rem; }
.endpoint-card:first-child .endpoint { font-size: clamp(1.35rem, 3.9vw, 2.5rem); }
.rows { margin: 0; }
.rows > div { display: grid; grid-template-columns: minmax(0, 2fr) minmax(0, 3fr); gap: .65rem; padding: .5rem 0; border-block-end: 1px solid var(--rule); }
.rows > div:last-child { border-block-end: 0; }
dt { color: var(--muted); }
dd { margin: 0; text-align: end; font-weight: 580; }
.tag { color: var(--unknown); background: var(--unknown-bg); border-radius: .35rem; display: inline-block; padding: .15rem .48rem; font-size: .8rem; }
.tag.good { color: var(--good); background: var(--good-bg); }
.tag.attention { color: var(--warn); background: var(--warn-bg); }
.tag.review { color: var(--accent); background: var(--accent-bg); }
.panel:has(.tag.attention) { border-block-start: 2px solid var(--warn); }
.rows > div:has(.tag.attention, .tag.review) { background: var(--paper); border-radius: .3rem; padding-inline: .35rem; }
.config-list { list-style: none; margin: .85rem 0 0; padding: 0; }
.config-list li { padding: .75rem 0; border-block-start: 1px solid var(--rule); break-inside: avoid; }
.config-list h3 { font-size: 1rem; margin: 0 0 .35rem; }
.config-list .tag { margin-inline-end: .55rem; }
.config-list dl { margin: 0; }
.config-list dl > div { display: grid; grid-template-columns: 5.4em minmax(0, 1fr); gap: .65rem; margin-block: .2rem; }
.config-list dd { text-align: start; font-weight: 400; }
.config-list .note { margin-block-start: .45rem; }
.score-line { display: flex; align-items: baseline; flex-wrap: wrap; gap: .55rem; margin-block: .6rem; }
.score-number { font-size: clamp(2.4rem, 5vw, 3.55rem); line-height: 1; color: var(--ink); font-variant-numeric: tabular-nums; }
.score-number small { color: var(--muted); font-size: .9rem; font-variant-numeric: tabular-nums; }
meter { width: 100%; height: 1.25rem; accent-color: var(--accent-strong); display: block; margin-block: .55rem .1rem; }
meter::-webkit-meter-bar { background: var(--unknown-bg); border: 1px solid var(--rule); border-radius: .2rem; }
meter::-webkit-meter-optimum-value { background: var(--accent-strong); border-radius: .13rem; }
.scale { display: flex; justify-content: space-between; color: var(--muted); font-size: .76rem; font-variant-numeric: tabular-nums; }
#score + .score-line ~ .note { margin-block-start: .9rem; }
table { margin-block-start: .45rem; width: 100%; border-collapse: collapse; table-layout: fixed; }
th, td { text-align: start; vertical-align: top; padding: .4rem .35rem; border-block-end: 1px solid var(--rule); overflow-wrap: anywhere; font-size: .8rem; }
th { color: var(--muted); font-weight: 650; }
tr:last-child td { border-block-end: 0; }
.history th:first-child { width: 25%; }
.history th:nth-child(2) { width: 45%; }
footer { border-block-start: 1px solid var(--rule); padding-block-start: 1.05rem; }
@media (max-width: 780px) { .egress-grid, .three { grid-template-columns: repeat(2, minmax(0, 1fr)); } .endpoint-card:first-child { grid-column: 1 / -1; } .network, .details { grid-template-columns: minmax(0, 1fr); } }
@media (max-width: 490px) { .egress-grid, .three { grid-template-columns: minmax(0, 1fr); } }
@media print {
  :root { color-scheme: light; }
  .theme-picker { display: none; }
  .toolbar { display: none; }
  body { background: var(--surface); }
  main { width: 100%; padding: 0; }
  h1, h2 { break-after: avoid; }
  tr, .endpoint-card { break-inside: avoid; }
}
"""


OUTCOMES = {
    "matched_https_egress": ("", "WebRTC：本次未发现出口差异", "采样到的公网 STUN 地址与同地址族的 HTTPS 出口一致。"),
    "possible_path_difference": ("attention", "WebRTC：发现可能的出口差异", "查看复核表中各个候选与同地址族 HTTPS 出口的比较。"),
    "inconclusive": ("neutral", "WebRTC：证据不足", "缺少可比的同地址族基准，或基准与国内出口相同。"),
    "no_public_stun_candidate": ("neutral", "WebRTC：未采集到公网候选", "这不能证明 WebRTC 已禁用或不会泄露。"),
    "unavailable": ("neutral", "WebRTC：深度复核未完成", "初筛证据仍列在下方。"),
}

COMPARISONS = {
    "matches_claude_https": "与 Claude HTTPS 完整地址一致",
    "matches_cloudflare_https": "与 Cloudflare HTTPS 完整地址一致",
    "differs_from_claude_https": "与同地址族 Claude HTTPS 地址不同",
    "differs_from_cloudflare_https": "与同地址族 Cloudflare HTTPS 地址不同",
    "matches_domestic_exit": "与国内 HTTPS 出口完整地址一致",
    "shared_https_and_domestic_exit": "HTTPS 基准与国内出口为同一地址",
    "missing_same_family_https_baseline": "无同地址族 HTTPS 基准",
}


def shown(value):
    return "未知" if value is None or value == "" else str(value)


def parts(*values):
    return "；".join(shown(value) for value in values if value is not None and value != "") or "未知"


def fact(label, value):
    return f"{label}：{shown(value)}"


def ip(value):
    return parts(value.get("family"), value.get("prefix")) if value else "未观测到"


def table(headers, rows, css=""):
    head = "".join(f'<th scope="col">{escape(label)}</th>' for label in headers)
    body = "".join("<tr>" + "".join(f"<td>{escape(shown(value))}</td>" for value in row) + "</tr>" for row in rows)
    return f'<table class="{css}"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>'


def panel(anchor, title, content, css=""):
    return f'<section class="panel {css}" aria-labelledby="{anchor}"><h2 id="{anchor}">{title}</h2>{content}</section>'


def tag(value, style=""):
    return f'<span class="tag {style}">{escape(shown(value))}</span>'


def rows(entries):
    return '<dl class="rows">' + "".join(f"<div><dt>{escape(label)}</dt><dd>{value}</dd></div>" for label, value in entries) + "</dl>"


def fields(entries):
    return rows((label, escape(shown(value))) for label, value in entries)


def grid(content, layout):
    return f'<div class="grid {layout}">{content}</div>'


def egress_cards(obs, deep):
    egress = obs.get("egress", {})
    baselines = deep.get("baselines", {})
    cards = []
    for key, label, address, note in (
        ("claude-exit", "E01 · Claude HTTPS 出口", egress.get("ip"), egress.get("geo")),
        ("cloudflare-exit", "Cloudflare HTTPS 出口", baselines.get("cloudflare_https"), "WebRTC 同地址族对照"),
        ("domestic-exit", "国内 HTTPS 出口", baselines.get("domestic"), "WebRTC 国内出口对照"),
    ):
        address = address or {}
        family = tag(address["family"], "review" if key == "claude-exit" and address["family"] == "IPv6" else "") if address.get("family") else ""
        content = f'<p class="endpoint">{escape(address.get("prefix") or "未观测到")}</p>'
        content += f'<p class="note">{escape(shown(note))}</p>'
        cards.append(f'<section class="panel endpoint-card" aria-labelledby="{key}"><div class="endpoint-head">'
                     f'<h2 id="{key}">{label}</h2>{family}</div>{content}</section>')
    return grid("".join(cards), "egress-grid")


GUIDE = "https://ip.net.coffee/claude/claudecode.html"


def config_review(obs, deep):
    """Return read-only follow-up checks, not claims about the CLI's actual route."""
    dns = obs.get("dns", {})
    if dns.get("site_verdict") == "可能泄露":
        yield ("attention", "D01", "Chrome 安全 DNS / 当前网络解析器", "dns", "#dns",
               parts("网页标记可能泄露", ip(dns.get("ip")), dns.get("provider")),
               "检查 Chrome → 设置 → 隐私和安全 → 安全性 → 使用安全 DNS，以及系统或现有网络客户端实际使用的解析器。只有发现不符合预期的解析器时，才修正对应设置。",
               "用同一浏览器与网络复测 DNS；若 Claude Code 也异常，在启动它的终端单独验证域名解析。")

    if deep.get("outcome") == "possible_path_difference":
        differences = [COMPARISONS.get(candidate.get("comparison")) for candidate in deep.get("candidates", [])
                       if candidate.get("comparison", "").startswith("differs_from_")
                       or candidate.get("comparison") == "matches_domestic_exit"]
        yield ("attention", "U02", "现有网络客户端的 UDP / STUN 路由", "webrtc", "#tcp",
               parts(*(differences or ["公网 STUN 与 HTTPS 对照不一致"])),
               "核对网络客户端的 UDP 接管、分流和直连规则。只有确认候选走了不符合预期的接口，才调整对应规则；不要仅凭浏览器 WebRTC 结果全局关闭 UDP。",
               "复跑 WebRTC 深度检测，确认公网 STUN 候选与同地址族的预期出口一致。")

    egress = obs.get("egress", {}).get("ip") or {}
    if egress.get("family") == "IPv6":
        yield ("review", "E01", "IPv6 路由与 Claude Code 实际连接", "claude-exit", "#ipv6",
               parts("浏览器 Claude 出口使用 IPv6", ip(egress)),
               "仅在 Claude Code 连不上或断线时，检查启动终端的代理配置、网络客户端的 IPv6 路由和分流规则。IPv6 地址本身不是故障，不建议全局禁用 IPv6。",
               "在相同网络下对照 IPv4 / IPv6 的域名解析和 HTTPS 连通性，再复现原来的 Claude Code 操作。")

    changes = obs.get("history", {}).get("exit_changes")
    if isinstance(changes, int) and changes > 0:
        yield ("review", "H01", "自动选路 / 故障切换", "history", "#ip-stable",
               f"浏览器历史中相邻记录间观察到 {changes} 次完整地址变化。",
               "仅在地址变化与断线同时出现时，核对现有网络客户端的自动选路、故障切换，以及是否发生网络切换；同一前缀内的地址变化不等于更换线路。",
               "记录变更前后的出口和断线时间，复跑检测并验证原操作。")


def attention_summary(findings, deep):
    items = [
        (level, f"{check} · {title}", f"config-{check}")
        for level, check, title, *_ in findings
    ]
    if deep.get("outcome") in ("inconclusive", "no_public_stun_candidate", "unavailable"):
        items.insert(0, ("review", OUTCOMES[deep["outcome"]][1], "webrtc"))
    if not items:
        return ""
    links = "".join(f'<li><a class="tag {level}" href="#{anchor}">{escape(label)}</a></li>'
                    for level, label, anchor in items)
    return ('<section class="summary neutral" aria-labelledby="attention-title">'
            '<h2 id="attention-title">需要关注</h2>'
            f'<ul class="attention-items">{links}</ul></section>')


def configuration_panel(findings):
    items = []
    for level, check, title, anchor, chapter, evidence, advice, verify in findings:
        items.append(f'<li id="config-{check}"><h3>{tag("优先复核" if level == "attention" else "有症状再核对", level)}'
                     f'<a href="#{anchor}">{check} · {escape(title)}</a></h3><dl>'
                     f'<div><dt>检测依据</dt><dd>{escape(evidence)}</dd></div>'
                     f'<div><dt>配置核对</dt><dd>{escape(advice)}</dd></div>'
                     f'<div><dt>验证方法</dt><dd>{escape(verify)}</dd></div></dl>'
                     f'<p class="note"><a href="{GUIDE}{chapter}">查看指南对应章节</a></p></li>')
    content = ('<p><strong>本次没有确认需要修复的配置。</strong> 浏览器证据不能证明 Claude Code 的实际出站路径。</p>'
               '<p class="note">仅在核对到配置与预期不一致时修改；评分、机房或广播属性、时区与语言差异不构成故障。</p>')
    if items:
        content += '<ul class="config-list">' + "".join(items) + '</ul>'
    return grid(panel("configuration", "配置复核与修复建议", content), "")


def score_panel(reputation):
    score = reputation.get("score")
    label = tag(reputation.get("label"))
    if type(score) is int and 0 <= score <= 100:
        content = (f'<div class="score-line"><strong class="score-number">{score} <small>/ 100</small></strong>{label}</div>'
                   f'<meter min="0" max="100" value="{score}" aria-labelledby="score">{score} / 100</meter>'
                   '<div class="scale" aria-hidden="true"><span>0</span><span>25</span><span>50</span><span>75</span><span>100</span></div>')
    else:
        content = f'<div class="score-line"><strong>无评分</strong>{label}</div>'
    return panel("score", "E02 · IP 纯净度", content + '<p class="note">Net.Coffee 估算，不代表 Claude 账号状态。</p>')


def account_risk_review(obs):
    obs = obs or {}
    abuse = obs.get("security", {}).get("abuse")
    dns = obs.get("dns", {})
    deep = obs.get("webrtc", {}).get("deep_check", {}).get("outcome")
    signals = {
        "abuse": {"有记录": "review", "无记录": "clear"}.get(abuse, "unknown"),
        "dns": ("review" if dns.get("site_verdict") == "可能泄露" else
                "clear" if dns.get("ip") and dns.get("site_verdict") == "未检测到泄露" else "unknown"),
        "webrtc": {"possible_path_difference": "review", "matched_https_egress": "clear"}.get(deep, "unknown"),
    }
    return {"account_risk": "unknown", "flagged": sum(value == "review" for value in signals.values()),
            "observed": sum(value != "unknown" for value in signals.values()), "total": len(signals), "signals": signals}


def account_risk_panel(review):
    labels = {"abuse": "S01 · 第三方 IP 滥用记录", "dns": "D01 · DNS 初筛", "webrtc": "U02 · WebRTC 深度复核"}
    states = {"review": ("需复核", "attention"), "clear": ("本次未发现异常", ""), "unknown": ("证据不足", "")}
    count = (f'{review["flagged"]} 项 / 已检测 {review["observed"]} 项' if review["observed"] else "未取得检测证据")
    content = rows((
        ("Claude 封号风险评分", tag("无法评估")),
        ("环境异常信号计数", escape(count)),
        ("检测覆盖率", escape(f'{review["observed"]} / {review["total"]} 项')),
        *((labels[key], tag(*states[value])) for key, value in review["signals"].items()),
    ))
    content += ('<p class="note">计数为需复核的环境检查项数，每项最多计一次；不是封号概率。IP 纯净度、地址族、IP 属性和地址变化不能用于推断账号处罚。未检测项不计为正常。</p>'
                '<p class="note">本次没有读取 Anthropic 账号状态或官方通知。实际账号限制请以官方通知为准，核对 '
                '<a href="https://www.anthropic.com/supported-countries">支持地区</a> 或联系 <a href="https://support.claude.com/">Claude 官方支持</a>。</p>')
    return grid(panel("account-risk", "A01 · Claude 账号风险评估", content), "")


def egress_details(obs):
    attrs, security = obs.get("attributes", {}), obs.get("security", {})
    origin = attrs.get("origin", {})
    attribute_panel = panel("attributes", "E03 / E04 · IP 属性与原生性", fields((
        ("地区", parts(attrs.get("country"), attrs.get("city"))), ("IP 属性", attrs.get("type")),
        ("ASN", attrs.get("asn")), ("运营商", attrs.get("provider")),
        ("原生性", {"native": "原生 IP", "broadcast": "广播 IP"}.get(origin.get("classification"))),
        ("地理定位 / 注册地", f'{shown(origin.get("located_country"))} / {shown(origin.get("registered_country"))}'),
    )))
    security_panel = panel("security", "S01 · IP 安全标记", rows((label, tag(value,
        "good" if value in ("未检测到", "否", "无记录") else "attention" if value in ("VPN", "代理", "Tor", "是", "有记录") else "",
    )) for label, value in (
        ("VPN", security.get("vpn")), ("代理", security.get("proxy")), ("Tor", security.get("tor")),
        ("爬虫", security.get("crawler")), ("滥用记录", security.get("abuse")),
    )))
    return grid(score_panel(obs.get("reputation", {})) + attribute_panel + security_panel, "three")


def network_section(obs, deep):
    dns, webrtc = obs.get("dns", {}), obs.get("webrtc", {})
    dns_verdict = dns.get("site_verdict")
    dns_content = rows((
        ("状态", tag(dns_verdict, "good" if dns.get("ip") and dns_verdict == "未检测到泄露" else "attention" if dns_verdict == "可能泄露" else "")),
        ("解析器出口", escape(ip(dns.get("ip")))), ("服务商", escape(shown(dns.get("provider")))),
    ))
    if not dns.get("ip"):
        dns_content += '<p class="note">未观测到解析器地址，证据不足。</p>'
    dns_panel = panel("dns", "D01 · DNS 泄露检测", dns_content)

    style, outcome, _ = OUTCOMES.get(deep.get("outcome"), OUTCOMES["unavailable"])
    candidates = deep.get("candidates", [])
    shallow = webrtc.get("site_verdict")
    explained_warning = shallow == "可能泄露" and deep.get("outcome") == "matched_https_egress"
    comparison = {"different_address_families": "Claude HTTPS 与 UDP 地址族不同", "same": "与 Claude HTTPS 完整地址一致",
                  "different": "与 Claude HTTPS 完整地址不同"}.get(webrtc.get("comparison"))
    result = rows((
        ("U01 · 初筛", tag("可能泄露（初筛提示，复核未发现差异）" if explained_warning else shallow,
                          "review" if explained_warning else "attention" if shallow == "可能泄露" else "")),
        ("UDP 出口", escape(parts(ip(webrtc.get("ip")), webrtc.get("country"), comparison))),
        ("U02 · 深度复核", tag(outcome, style or "good")),
    ))
    if "candidates" in deep:
        result += f'<p class="note">公网 STUN 候选：{len(candidates)} 个</p>'
    if candidates:
        result += table(("脱敏地址", "归属地", "完整地址比较"), (
            (ip(candidate.get("ip")), candidate.get("geo"), COMPARISONS.get(candidate.get("comparison"), "未取得比较结果"))
            for candidate in candidates
        ))
    for key, label in (("reason", "复核未完成"), ("cleanup_warning", "深度复核会话关闭异常")):
        if deep.get(key):
            result += f'<p class="note">{label}：{escape(shown(deep[key]))}</p>'
    return grid(dns_panel + panel("webrtc", "WebRTC / UDP 检测", result), "network")


def device_section(device):
    return panel("device", "B01 / B02 · 时区、浏览器与指纹", fields((
        ("时区", device.get("timezone")), ("语言", device.get("language")),
        ("操作系统 / 浏览器", device.get("os_browser")), ("Cookie", device.get("cookies_enabled")),
        ("WebGL 渲染器", device.get("renderer")), ("Canvas 指纹", device.get("canvas")), ("WebGL 指纹", device.get("webgl")),
    )))


def history_section(history):
    entries = history.get("entries", [])
    changes = history.get("exit_changes")
    if entries:
        summary = f"{len(entries)} 条记录；相邻记录间完整地址变化 {shown(changes)} 次。" if changes is not None else f"{len(entries)} 条记录；无法比较全部地址。"
        content = table(("时间", "出口（脱敏）", "与本次完整地址"), (
            (entry.get("time"), parts(ip(entry.get("ip")), entry.get("city")),
             {True: "一致", False: "不一致"}.get(entry.get("matches_current_egress"), "未知")) for entry in entries
        ), "history")
    else:
        summary = "站点没有保存记录。" if history.get("state") == "empty" else "未读取到历史面板。"
        content = ""
    highlight = tag("出口地址有变化", "review") if isinstance(changes, int) and changes > 0 else ""
    return panel("history", "H01 · Claude 出口历史", f'{highlight}<p class="note">{summary}</p>{content}')


def code_path_section(path):
    endpoint = path.get("configured_endpoint") or {}
    kind = {"loopback": "本地回环网关", "localhost": "localhost 主机名", "hostname": "主机名（已脱敏）", "address": "IP 字面地址（已脱敏）"}.get(endpoint.get("kind"))
    if path.get("endpoint_ambiguous"):
        configured = "多个不同的端点配置，生效值未确认"
    else:
        configured = parts(kind, endpoint.get("family"), f'端口 {endpoint["port"]}' if endpoint.get("port") else None)
    kinds = {"loopback": "回环", "benchmark_range": "保留测试地址段（可能为 Fake-IP）", "global_address": "公网地址范围", "non_global": "非公网地址"}
    states = {"reachable": "本地 TCP 可连接（未发送 HTTP 请求）", "unreachable": "本地 TCP 连接失败", "not_tested": "未探测"}
    probe = path.get("probe", {})
    probe_state = {"not_requested": "未请求主动测试", "completed": "测试请求成功", "failed": "测试请求失败", "unavailable": "主动测试未完成"}.get(probe.get("state"), "未知")
    body = fields((("Claude Code", "已安装" if path.get("installed") else "未检测到"),
                   ("配置端点", configured), ("网关 TCP", states.get(path.get("loopback_tcp"))),
                   ("主动请求", parts(probe_state, f'API {probe["api_duration_ms"]} ms' if probe.get("api_duration_ms") is not None else None, probe.get("reason"))),
                   ("最终公网出口", "未确认；本机观察无法确定远端代理到模型服务的地址族")))
    snapshots = [("Claude Code 当前连接", path.get("cli_connections", [])), ("本地监听进程当前连接", path.get("gateway_connections", []))]
    for title, connections in snapshots:
        body += f'<p class="note">{title}</p>'
        if connections:
            body += table(("地址族", "对端范围", "连接数"), ((c.get("family"), kinds.get(c.get("kind")), c.get("count")) for c in connections))
        else:
            body += '<p class="note">未观测到连接或采集不可用，不代表没有网络流量。</p>'
    if probe.get("state") in ("completed", "failed"):
        observed = probe.get("cli_connections", [])
        body += '<p class="note">本次测试进程观测到的 TCP 对端</p>'
        body += table(("地址族", "范围"), ((c.get("family"), kinds.get(c.get("kind"))) for c in observed)) if observed else '<p class="note">采样期间未捕获连接。</p>'
        body += '<p class="note">测试期间网关流量增量（可能含其他请求）</p>'
        traffic = probe.get("gateway_traffic", [])
        interfaces = {"tunnel": "TUN", "other": "其他接口", "loopback": "回环"}
        body += table(("地址族", "对端范围", "接口", "字节"), ((c.get("family"), kinds.get(c.get("kind")), interfaces.get(c.get("interface")), c.get("bytes")) for c in traffic)) if traffic else '<p class="note">未捕获网关流量增量。</p>'
    retest = probe.get("same_domain_retest", {})
    trace_state = retest.get("state")
    body += '<h3>同域公网出口复测</h3>'
    trace_ip = retest.get("ip") or {}
    state_labels = {"observed": "同域复测成功", "trace_unavailable": "上游域名未返回可验证公网地址",
                    "ambiguous": "请求窗口内有多条候选记录，无法唯一匹配", "no_match": "未找到对应上游记录",
                    "unsupported_host": "没有受支持的同域 trace", "log_unavailable": "本地上游日志不可用",
                    "request_failed": "主动请求未成功"}
    body += fields((("复测状态", state_labels.get(trace_state, "未运行同域复测")),
                    ("上游域名", retest.get("host")), ("请求日志时间", retest.get("request_time")),
                    ("复测时间", retest.get("trace_time")), ("公网来源（脱敏）", ip(trace_ip)),
                    ("地区 / 边缘节点", parts(trace_ip.get("location"), trace_ip.get("edge")))))
    body += '<p class="note">同域复测使用独立、无凭据的终端 HTTPS 请求。上游域名来自请求时间窗口内唯一匹配的本地 Magpie 记录；域名相同不保证代理路径相同。此结果不是原模型请求的源地址。</p>'
    body += '<p class="note">配置地址族、操作系统 TCP 套接字和服务端看到的公网出口分别是不同证据。网关并发流量无法仅凭时间关联归因给一次请求；此面板不使用浏览器出口推断 CLI 出口。</p>'
    return grid(panel("code-path", "C01 · Claude Code 实际网络路径", body), "")


def render_html(report):
    obs = report.get("observation")
    subtitle = '<p class="note">浏览器面板仅涵盖当前浏览器和本次采样；Claude Code 面板仅涵盖其本机配置与连接证据，不代表远端公网出口。</p>'
    if obs is None:
        overview = f'<div class="summary attention"><strong>检测未完成</strong><p>{escape(fact("原因", report.get("error")))}</p></div>'
        content = ""
    else:
        deep = obs.get("webrtc", {}).get("deep_check", {})
        findings = list(config_review(obs, deep))
        overview = attention_summary(findings, deep)
        content = (egress_cards(obs, deep) + egress_details(obs) + network_section(obs, deep)
                   + (code_path_section(report["claude_code_path"]) if "claude_code_path" in report else "")
                   + grid(device_section(obs.get("device", {})) + history_section(obs.get("history", {})), "details")
                   + configuration_panel(findings))
    if obs is None and "claude_code_path" in report:
        content += code_path_section(report["claude_code_path"])
    content = account_risk_panel(report.get("account_risk_review") or account_risk_review(obs)) + content
    cleanup = report.get("cleanup_warning")
    if cleanup:
        content += f'<p class="note">浏览器会话关闭异常：{escape(shown(cleanup))}</p>'
    return f'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="Claude 当前浏览器出口、DNS、WebRTC、设备与地址历史的本机检测报告。">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>Claude Doctor｜本机环境检测</title>
<style>
{STYLE}</style>
</head>
<body>
<main>
<div class="toolbar">
<nav aria-label="报告导航"><a href="#report-start">本机报告</a><a href="#account-risk">账号风险</a>{'<a class="jump" href="#configuration">配置建议</a><a href="#score">IP 画像</a><a href="#webrtc">WebRTC</a><a href="#history">出口历史</a>' if obs is not None else ''}{'<a href="#code-path">Claude Code 路径</a>' if "claude_code_path" in report else ''}</nav>
<fieldset class="theme-picker">
<legend class="visually-hidden">报告外观</legend>
<label class="theme-option"><input type="radio" name="report-theme" id="theme-system" checked><span>跟随系统</span></label>
<label class="theme-option"><input type="radio" name="report-theme" id="theme-light"><span>浅色</span></label>
<label class="theme-option"><input type="radio" name="report-theme" id="theme-dark"><span>深色</span></label>
</fieldset>
</div>
<header id="report-start">
<h1>Claude Doctor 本机环境检测</h1>
<p class="note">本次浏览器网络快照；地址与指纹已脱敏。</p>
<div class="meta"><time>{escape(shown(report.get('timestamp')))}</time><span>{escape(shown(report.get('context')))}</span></div>
</header>
{overview}
{content}
<footer>
<p><a href="https://ip.net.coffee/claude/">Net.Coffee Claude 检测</a> / <a href="https://ip.net.coffee/webrtc/">WebRTC 深度检测</a></p>
{subtitle}
</footer>
</main>
</body>
</html>
'''
