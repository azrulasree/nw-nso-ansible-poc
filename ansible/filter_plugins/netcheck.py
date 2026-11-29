"""Parsers and checks used by the pre/post-change and compliance playbooks.

Kept as plain Python (no Ansible imports in the logic) so the same code is unit
tested in tests/test_netcheck.py and reused by the playbooks as Jinja2 filters.

Supported platforms: iosxr, nxos, iosxe.
"""

import re

IPV4 = r"\d{1,3}(?:\.\d{1,3}){3}"

# Same column layout on IOS-XR, NX-OS and IOS-XE:
# Neighbor  V/Spk  AS  MsgRcvd  MsgSent  TblVer  InQ  OutQ  Up/Down  State/PfxRcd
_BGP_ROW = re.compile(
    rf"^\*?({IPV4})\s+\S+\s+(\S+)\s+(?:\d+\s+){{5}}(\S+)\s+(\S+)\s*$"
)

_IOSXE_INTF = re.compile(
    r"^(\S+)\s+(\S+)\s+(?:YES|NO)\s+\S+\s+(up|down|administratively down)\s+(up|down)\s*$"
)
_IOSXR_INTF = re.compile(r"^(\S+)\s+(\S+)\s+(Up|Down|Shutdown)\s+(Up|Down)\b")
_NXOS_INTF = re.compile(r"^(\S+)\s+(\S+)\s+protocol-(up|down)/link-(up|down)/admin-(up|down)\s*$")

_ISIS_ROW = re.compile(r"^(\S+)\s+(\S+)\s+\S+\s+(Up|Init|Down)\s+\d+")

PLATFORMS = ("iosxr", "nxos", "iosxe")

SEVERITY_ORDER = {"info": 0, "low": 1, "medium": 2, "high": 3, "critical": 4}


def _platform(value):
    """Accept 'iosxr' or an ansible_network_os such as 'cisco.iosxr.iosxr'."""
    short = str(value).split(".")[-1]
    if short == "ios":
        short = "iosxe"
    if short not in PLATFORMS:
        raise ValueError(f"unsupported platform: {value}")
    return short


def parse_bgp_summary(text):
    """Return one dict per neighbour from 'show (ip) bgp (ipv4 unicast) summary'."""
    peers = []
    for line in (text or "").splitlines():
        m = _BGP_ROW.match(line.strip())
        if not m:
            continue
        neighbor, remote_as, up_down, state = m.groups()
        established = state.isdigit()
        peers.append(
            {
                "neighbor": neighbor,
                "remote_as": remote_as,
                "up_down": up_down,
                "state": "Established" if established else state,
                "prefixes": int(state) if established else 0,
            }
        )
    return peers


def parse_interfaces(text, platform):
    """Return {name, ip, admin_up, oper_up} for each interface in the brief output."""
    platform = _platform(platform)
    rows = []
    for line in (text or "").splitlines():
        line = line.strip()
        if platform == "iosxe":
            m = _IOSXE_INTF.match(line)
            if m:
                name, ip, status, proto = m.groups()
                rows.append(
                    {
                        "name": name,
                        "ip": ip,
                        "admin_up": status != "administratively down",
                        "oper_up": proto == "up",
                    }
                )
        elif platform == "iosxr":
            m = _IOSXR_INTF.match(line)
            if m:
                name, ip, status, proto = m.groups()
                rows.append(
                    {
                        "name": name,
                        "ip": ip,
                        "admin_up": status != "Shutdown",
                        "oper_up": proto == "Up",
                    }
                )
        else:
            m = _NXOS_INTF.match(line)
            if m:
                name, ip, proto, _link, admin = m.groups()
                rows.append(
                    {
                        "name": name,
                        "ip": ip,
                        "admin_up": admin == "up",
                        "oper_up": proto == "up",
                    }
                )
    return rows


def parse_isis_neighbors(text):
    """Return {system_id, interface, state} for each IS-IS adjacency (IOS-XR)."""
    rows = []
    for line in (text or "").splitlines():
        m = _ISIS_ROW.match(line.strip())
        if m and not line.strip().startswith("System"):
            rows.append({"system_id": m.group(1), "interface": m.group(2), "state": m.group(3)})
    return rows


def parse_state(outputs, platform):
    """Turn {check_name: raw_text} into a structured device state.

    Recognised check names: bgp, interfaces, isis. Anything else is kept raw only.
    """
    platform = _platform(platform)
    state = {"platform": platform, "bgp": [], "interfaces": [], "isis": None}
    if "bgp" in outputs:
        state["bgp"] = parse_bgp_summary(outputs["bgp"])
    if "interfaces" in outputs:
        state["interfaces"] = parse_interfaces(outputs["interfaces"], platform)
    if "isis" in outputs:
        state["isis"] = parse_isis_neighbors(outputs["isis"])
    state["summary"] = {
        "bgp_established": sum(1 for p in state["bgp"] if p["state"] == "Established"),
        "bgp_total": len(state["bgp"]),
        "prefixes_received": sum(p["prefixes"] for p in state["bgp"]),
        "interfaces_up": sum(1 for i in state["interfaces"] if i["oper_up"]),
        "interfaces_total": len(state["interfaces"]),
        "isis_up": None
        if state["isis"] is None
        else sum(1 for a in state["isis"] if a["state"] == "Up"),
    }
    return state


def _overall(findings):
    severities = {f["severity"] for f in findings}
    if "fail" in severities:
        return "FAIL"
    if "warn" in severities:
        return "WARN"
    return "PASS"


def compare_state(pre, post, prefix_drop_pct=20):
    """Compare pre- and post-change state and list what regressed.

    FAIL: an Established BGP neighbour is no longer Established, an interface that
          was operationally up is down (and not admin-shut), or IS-IS adjacencies dropped.
    WARN: prefixes from a neighbour dropped by more than prefix_drop_pct percent,
          or an interface was administratively shut during the change.
    INFO: new BGP neighbours or interfaces that came up (expected for a turn-up).
    """
    findings = []

    pre_bgp = {p["neighbor"]: p for p in pre.get("bgp", [])}
    post_bgp = {p["neighbor"]: p for p in post.get("bgp", [])}
    for nbr, before in pre_bgp.items():
        after = post_bgp.get(nbr)
        if before["state"] != "Established":
            continue
        if after is None:
            findings.append({"severity": "fail", "check": "bgp", "detail": f"neighbour {nbr} removed"})
        elif after["state"] != "Established":
            findings.append(
                {
                    "severity": "fail",
                    "check": "bgp",
                    "detail": f"neighbour {nbr} (AS {before['remote_as']}) Established -> {after['state']}",
                }
            )
        elif before["prefixes"] and after["prefixes"] < before["prefixes"] * (1 - prefix_drop_pct / 100):
            findings.append(
                {
                    "severity": "warn",
                    "check": "bgp",
                    "detail": f"neighbour {nbr} prefixes {before['prefixes']} -> {after['prefixes']}",
                }
            )
    for nbr, after in post_bgp.items():
        if nbr not in pre_bgp:
            findings.append(
                {
                    "severity": "info",
                    "check": "bgp",
                    "detail": f"new neighbour {nbr} (AS {after['remote_as']}) is {after['state']}",
                }
            )

    pre_if = {i["name"]: i for i in pre.get("interfaces", [])}
    post_if = {i["name"]: i for i in post.get("interfaces", [])}
    for name, before in pre_if.items():
        after = post_if.get(name)
        if not before["oper_up"] or after is None:
            continue
        if not after["admin_up"]:
            findings.append({"severity": "warn", "check": "interfaces", "detail": f"{name} administratively shut"})
        elif not after["oper_up"]:
            findings.append({"severity": "fail", "check": "interfaces", "detail": f"{name} went down"})
    for name, after in post_if.items():
        before = pre_if.get(name)
        if after["oper_up"] and (before is None or not before["oper_up"]):
            findings.append({"severity": "info", "check": "interfaces", "detail": f"{name} is now up"})

    pre_isis = (pre.get("summary") or {}).get("isis_up")
    post_isis = (post.get("summary") or {}).get("isis_up")
    if pre_isis is not None and post_isis is not None and post_isis < pre_isis:
        findings.append(
            {"severity": "fail", "check": "isis", "detail": f"IS-IS adjacencies up {pre_isis} -> {post_isis}"}
        )

    return {"status": _overall(findings), "findings": findings}


def compliance_check(config, rules):
    """Evaluate a running config against a list of rules.

    Each rule: {id, description, severity, type: required|forbidden, pattern}.
    Patterns are multiline regular expressions.
    Status: FAIL if a high/critical rule fails, WARN if only low/medium rules fail.
    """
    results = []
    for rule in rules:
        found = re.search(rule["pattern"], config or "", re.MULTILINE) is not None
        passed = found if rule["type"] == "required" else not found
        results.append(
            {
                "id": rule["id"],
                "description": rule["description"],
                "severity": rule["severity"],
                "result": "PASS" if passed else "FAIL",
            }
        )
    failed = [r for r in results if r["result"] == "FAIL"]
    worst = max((SEVERITY_ORDER[r["severity"]] for r in failed), default=-1)
    if worst >= SEVERITY_ORDER["high"]:
        status = "FAIL"
    elif failed:
        status = "WARN"
    else:
        status = "PASS"
    score = round(100 * (len(results) - len(failed)) / len(results)) if results else 100
    return {"status": status, "score": score, "results": results}


def normalize_config(config):
    """Drop lines that change on every 'show running-config' so backups diff cleanly."""
    volatile = (
        re.compile(r"^Building configuration"),
        re.compile(r"^Current configuration\s*:"),
        re.compile(r"^!! Last configuration change"),
        re.compile(r"^!Time:"),
        re.compile(r"^!Running configuration last done at"),
        re.compile(r"^! Last configuration change at"),
        re.compile(r"^! NVRAM config last updated"),
        re.compile(r"^(Mon|Tue|Wed|Thu|Fri|Sat|Sun) \w{3} +\d+ "),
    )
    lines = [ln.rstrip() for ln in (config or "").splitlines()]
    kept = [ln for ln in lines if not any(p.match(ln) for p in volatile)]
    return "\n".join(kept).strip() + "\n"


class FilterModule:
    def filters(self):
        return {
            "netcheck_parse_state": parse_state,
            "netcheck_compare": compare_state,
            "netcheck_compliance": compliance_check,
            "netcheck_normalize_config": normalize_config,
        }
