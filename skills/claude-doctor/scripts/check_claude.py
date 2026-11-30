#!/usr/bin/env python3
"""Inspect this browser's Claude egress using the Net.Coffee diagnostic page."""

import argparse
import ipaddress
import json
import os
import re
import subprocess
from datetime import datetime
from urllib.parse import quote, unquote
from uuid import uuid4


ORIGIN = "https://ip.net.coffee"
PAGE = ORIGIN + "/claude/"
WEBRTC_PAGE = ORIGIN + "/webrtc/"
READY = "html:has(#dnsLeakContent .risk-value):has(#udpLeakContent .risk-value):has(#deviceContent .risk-value)"
PANELS = ("propsContent", "securityContent", "dnsLeakContent", "udpLeakContent", "deviceContent")


class CheckError(Exception):
    pass


def read_text(key, selector):
    return {"key": key, "selector": selector, "read": "text"}


def read_link(key, selector):
    return {"key": key, "selector": selector, "read": "attribute", "attribute": "href"}


def bsk(*args, timeout=12):
    try:
        result = subprocess.run(["bsk", *args], capture_output=True, timeout=timeout)
    except FileNotFoundError as error:
        raise CheckError("bsk_unavailable") from error
    except subprocess.TimeoutExpired as error:
        raise CheckError(f"bsk_{args[0]}_timeout") from error
    except OSError as error:
        raise CheckError(f"bsk_{args[0]}_could_not_start") from error
    if result.returncode != 0:
        # Browser CLI errors can include page contents and full URLs.
        raise CheckError(f"bsk_{args[0]}_failed")
    return result.stdout


def bsk_json(*args):
    try:
        return json.loads(bsk(*args, "--json"))
    except ValueError as error:
        raise CheckError(f"bsk_{args[0]}_invalid_response") from error


def select_browser(requested):
    browsers = bsk_json("browsers")
    if not isinstance(browsers, list):
        raise CheckError("bsk_browsers_invalid_response")
    if requested:
        browsers = [browser for browser in browsers if requested in (browser.get("instance_id"), browser.get("label"))]
    if not browsers:
        raise CheckError("requested_browser_not_connected" if requested else "no_browser_connected")
    if len(browsers) > 1:
        raise CheckError("select_browser_by_id_or_unique_label")
    browser = browsers[0]
    if browser.get("unresponsive") or not browser.get("instance_id"):
        raise CheckError("browser_unresponsive")
    return browser


def read_dom(scope, selector, fields, *, page=PAGE):
    response = bsk_json(
        "read", "--scope", scope, "--selector", selector,
        "--fields-json", json.dumps(fields), "--max-nodes", "50",
    )
    if not isinstance(response, dict) or response.get("page_url") != page or response.get("frame_url") != page:
        raise CheckError("diagnostic_page_not_loaded")
    if response.get("truncated") or not isinstance(response.get("items"), list):
        raise CheckError("diagnostic_read_incomplete")
    return [item["values"] for item in response["items"]]


def collect_dom(scope):
    identity = read_dom(scope, "html", [
        read_link("egress_link", "#ipAddrClaude a.ip-link"),
        read_link("domestic_link", "#ipAddrCN a.ip-link"),
        read_link("cloudflare_link", "#ipAddr a.ip-link"),
        read_text("egress_geo", "#ipGeoClaude .geo-text"),
        read_text("score", "#gaugeScore > span:first-child"),
        read_text("grade", "#gaugeScore .tag"),
        read_text("history_message", "#ipHistoryContent:not(:has(.risk-row))"),
    ])[0]
    identity["history_empty"] = text(identity.get("history_message")) == "暂无历史记录"
    rows = {}
    for row in read_dom(scope, ",".join(f"#{panel} .risk-row" for panel in PANELS), [
        read_text("label", ".risk-label"),
        read_text("value", ".risk-value"),
        read_text("dns_value", "#dnsLeakContent .risk-value"),
        read_text("udp_value", "#udpLeakContent .risk-value"),
    ]):
        label = text(row.get("label"))
        if label == "状态":
            rows["dns_status"] = row.get("dns_value") or rows.get("dns_status")
            rows["udp_status"] = row.get("udp_value") or rows.get("udp_status")
        elif label:
            rows[label] = row.get("value")
    history = read_dom(scope, "#ipHistoryContent > .risk-row", [
        read_text("time", ".risk-label"),
        read_link("link", "a.ip-link"),
        read_text("city", ".risk-value > span:last-child"),
    ])
    return identity, rows, history


def text(value):
    if not isinstance(value, str):
        return None
    cleaned = " ".join("".join(char if char.isprintable() else " " for char in value).split())
    return cleaned[:180] or None


def parse_ip(value):
    if not value or "%" in value:
        return None
    try:
        return ipaddress.ip_address(value)
    except ValueError:
        return None


def ip_from_link(link):
    if not isinstance(link, str) or not link.startswith("/ip/"):
        return None
    return parse_ip(unquote(link[len("/ip/"):]))


def ip_from_field(value):
    words = (text(value) or "").split()
    return parse_ip(words[0]) if words else None


def mask_ip(address):
    if address is None:
        return None
    if address.version == 4:
        prefix = ".".join(str(address).split(".")[:2]) + ".x.x"
    else:
        blocks = address.exploded.split(":")[:2]
        prefix = ":".join(format(int(block, 16), "x") for block in blocks) + ":…"
    return {"family": f"IPv{address.version}", "prefix": prefix}


def mask_fingerprint(value):
    identifier = text(value)
    if identifier and re.fullmatch(r"[0-9A-Fa-f]{1,8}", identifier):
        return identifier[:4] + "…" if len(identifier) > 4 else "available"
    return None


def lookup_origin(address):
    if address is None:
        return {}
    url = f"{ORIGIN}/api/ip/lookup/{quote(str(address), safe='')}"
    curl = "curl.exe" if os.name == "nt" else "curl"
    try:
        result = subprocess.run([
            curl, "-q", "--silent", "--fail", "--proto", "=https", "--connect-timeout", "5",
            "--max-time", "12", "--max-filesize", "1048576", url,
        ], capture_output=True, timeout=14, check=True)
        data = json.loads(result.stdout)
    except (OSError, subprocess.SubprocessError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def origin_classification(data):
    def country(key):
        value = data.get(key)
        return value.upper() if isinstance(value, str) and re.fullmatch(r"[A-Za-z]{2}", value) else None

    location = country("countryCode")
    registered = country("registered_country_code")
    classification = "unknown"
    if location and registered and data.get("is_public_service") is not True:
        classification = "native" if location == registered else "broadcast"
    return {"classification": classification, "located_country": location, "registered_country": registered}


def project_history(entries, current, empty):
    addresses = [ip_from_link(row.get("link")) for row in entries]
    return {
        "state": "observed" if entries else "empty" if empty else "unavailable",
        "exit_changes": sum(left != right for left, right in zip(addresses, addresses[1:]))
        if entries and all(address is not None for address in addresses) else None,
        "entries": [
            {
                "time": (text(row.get("time")) or "").removesuffix(" (当前)") or None,
                "ip": mask_ip(address),
                "city": text(row.get("city")),
                "matches_current_egress": address == current if address is not None and current is not None else None,
            }
            for row, address in zip(entries, addresses)
        ],
    }


def project_report(identity, rows, history, origin_data):
    current = ip_from_link(identity.get("egress_link"))
    dns = ip_from_field(rows.get("DNS 出口"))
    udp = ip_from_field(rows.get("UDP 出口"))
    comparison = None
    if current is not None and udp is not None:
        if current.version != udp.version:
            comparison = "different_address_families"
        else:
            comparison = "same" if current == udp else "different"
    score = text(identity.get("score"))
    score = int(score) if score and re.fullmatch(r"(?:100|[0-9]{1,2})", score) else None
    return {
        "egress": {"ip": mask_ip(current), "geo": text(identity.get("egress_geo"))},
        "reputation": {"score": score, "label": text(identity.get("grade"))},
        "attributes": {
            "country": text(rows.get("地区")), "city": text(rows.get("城市")),
            "asn": text(rows.get("ASN")), "provider": text(rows.get("运营商")),
            "type": text(rows.get("IP 属性")), "origin": origin_classification(origin_data),
        },
        "security": {key: text(rows.get(label)) for key, label in (
            ("vpn", "VPN"), ("proxy", "代理 (Proxy)"), ("tor", "Tor"),
            ("crawler", "机器人 (Crawler)"), ("abuse", "滥用记录"),
        )},
        "dns": {"site_verdict": text(rows.get("dns_status")), "ip": mask_ip(dns), "provider": text(rows.get("服务商"))},
        "webrtc": {
            "site_verdict": text(rows.get("udp_status")), "ip": mask_ip(udp),
            "country": text(rows.get("归属地")), "comparison": comparison,
        },
        "device": {
            "timezone": text(rows.get("时区")), "language": text(rows.get("语言")),
            "os_browser": text(rows.get("操作系统 / 浏览器")), "cookies_enabled": text(rows.get("Cookie")),
            "renderer": text(rows.get("WebGL 渲染器")),
            "canvas": mask_fingerprint(rows.get("Canvas 指纹")), "webgl": mask_fingerprint(rows.get("WebGL 指纹")),
        },
        "history": project_history(history, current, identity.get("history_empty")),
    }


def compare_stun(address, claude, cloudflare, domestic):
    baseline = claude if claude and claude.version == address.version else None
    baseline_label = "claude_https"
    if baseline is None and cloudflare and cloudflare.version == address.version:
        baseline, baseline_label = cloudflare, "cloudflare_https"
    if address == domestic:
        return "shared_https_and_domestic_exit" if address == baseline else "matches_domestic_exit"
    if baseline is None:
        return "missing_same_family_https_baseline"
    if address == baseline:
        return "matches_" + baseline_label
    return "differs_from_" + baseline_label


def assess_webrtc(identity, rows):
    claude = ip_from_link(identity.get("egress_link"))
    domestic = ip_from_link(identity.get("domestic_link"))
    cloudflare = ip_from_link(identity.get("cloudflare_link"))
    candidates = {}
    for row in rows:
        if text(row.get("type")) != "公网 (STUN)":
            continue
        address = ip_from_field(row.get("ip"))
        if address is None or not address.is_global or address.is_multicast:
            continue
        candidates[address] = {
            "ip": mask_ip(address), "geo": text(row.get("geo")),
            "comparison": compare_stun(address, claude, cloudflare, domestic),
        }
    comparisons = [item["comparison"] for item in candidates.values()]
    if not comparisons:
        outcome = "no_public_stun_candidate"
    elif any(item.startswith("differs_from_") or item == "matches_domestic_exit" for item in comparisons):
        outcome = "possible_path_difference"
    elif all(item in ("matches_claude_https", "matches_cloudflare_https") for item in comparisons):
        outcome = "matched_https_egress"
    else:
        outcome = "inconclusive"
    return {
        "outcome": outcome,
        "baselines": {"claude_https": mask_ip(claude), "cloudflare_https": mask_ip(cloudflare), "domestic": mask_ip(domestic)},
        "candidates": list(candidates.values()),
    }


def collect_webrtc(scope, browser_id, identity):
    result = {"source": WEBRTC_PAGE}
    button = "#testBtn"
    try:
        snapshot = bsk("open", WEBRTC_PAGE, "--browser", browser_id, "--scope", scope, "--quiet", timeout=25)
        start = re.search(r'^\s*(@e\d+) button "开始检测"(?:\s|$)', snapshot.decode("utf-8", errors="replace"), re.MULTILINE)
        readiness = read_dom(scope, button, [{"key": "label", "read": "text"}], page=WEBRTC_PAGE)
        if start is None or len(readiness) != 1 or text(readiness[0].get("label")) != "开始检测":
            raise CheckError("webrtc_start_button_unavailable")
        ref = start.group(1)
        bsk(
            "click", ref, "--scope", scope,
            "--expect", json.dumps([{"target": ref, "field": "text", "equals": readiness[0]["label"]}]),
            "--timeout", "8s", "--quiet",
        )
        bsk(
            "wait-for-element", "#verdictArea .verdict", "--timeout", "35s",
            "--scope", scope, "--quiet", timeout=38,
        )
        fields = read_dom(scope, "html", [
            read_text("verdict", "#verdictArea .verdict"), read_text("button", button),
        ], page=WEBRTC_PAGE)
        if not fields or text(fields[0].get("button")) != "重新检测" or not text(fields[0].get("verdict")):
            raise CheckError("webrtc_detection_incomplete")
        rows = read_dom(scope, "#resultBody tr", [
            read_text("ip", "td:nth-child(2)"), read_text("type", "td:nth-child(3)"), read_text("geo", "td:nth-child(4)"),
        ], page=WEBRTC_PAGE)
        result.update(assess_webrtc(identity, rows))
    except CheckError as error:
        result.update(outcome="unavailable", reason=str(error))
    finally:
        try:
            bsk("close", "--scope", scope, "--quiet")
        except CheckError as error:
            result["cleanup_warning"] = str(error)
    return result


def collect(requested_browser):
    result = {"timestamp": datetime.now().astimezone().isoformat(timespec="seconds"), "source": PAGE}
    scope = "claude-doctor-" + uuid4().hex[:12]
    try:
        browser = select_browser(requested_browser)
        result["context"] = f"{browser.get('browser_name', 'Chromium')} (local BrowserSkill profile)"
    except CheckError as error:
        return {**result, "error": str(error)}

    try:
        bsk("open", PAGE, "--browser", browser["instance_id"], "--scope", scope, "--quiet", timeout=25)
        # A wait timeout still permits collection of panels that did finish.
        bsk("wait-for-element", READY, "--state", "attached", "--timeout", "24s", "--scope", scope, "--quiet", timeout=27)
        identity, rows, history = collect_dom(scope)
        address = ip_from_link(identity.get("egress_link"))
        result["observation"] = project_report(identity, rows, history, lookup_origin(address))
        result["observation"]["webrtc"]["deep_check"] = collect_webrtc(scope + "-webrtc", browser["instance_id"], identity)
    except CheckError as error:
        result["error"] = str(error)
    finally:
        try:
            bsk("close", "--scope", scope, "--quiet")
        except CheckError as error:
            result["cleanup_warning"] = str(error)
    return result


def main():
    from claude_html_report import account_risk_review, render_html
    from claude_code_path import collect_code_path
    from pathlib import Path
    import sys

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--browser", help="BrowserSkill instance ID or unique label for the profile to inspect")
    parser.add_argument("--format", choices=("html", "json"), default="html", help="report format (default: html)")
    parser.add_argument("--output", type=Path, help="write UTF-8 to a new file instead of stdout")
    parser.add_argument("--probe-claude-code", action="store_true", help="send one minimal Claude Code request and observe local TCP traffic (may consume quota)")
    args = parser.parse_args()

    def emit(stream):
        report = collect(args.browser)
        report["claude_code_path"] = collect_code_path(active=args.probe_claude_code)
        report["account_risk_review"] = account_risk_review(report.get("observation"))
        content = render_html(report) if args.format == "html" else json.dumps(report, ensure_ascii=True, indent=2) + "\n"
        stream.write(content.encode("utf-8"))

    if args.output is None:
        emit(sys.stdout.buffer)
    else:
        try:
            with args.output.open("xb") as stream:
                emit(stream)
        except OSError as error:
            parser.exit(1, f"{parser.prog}: {error}\n")


if __name__ == "__main__":
    main()
