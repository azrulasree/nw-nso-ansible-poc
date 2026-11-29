from pathlib import Path

import pytest
import yaml

import netcheck

FIX = Path(__file__).resolve().parents[1] / "ansible" / "fixtures"
RULES = yaml.safe_load(
    (Path(__file__).resolve().parents[1] / "ansible" / "vars" / "compliance_rules.yml").read_text()
)["compliance_rules"]
PLATFORM = {"pe1": "iosxr", "pe2": "iosxr", "leaf1": "nxos", "leaf2": "nxos", "ce1": "iosxe"}


def load(phase, host):
    outputs = {p.stem: p.read_text() for p in (FIX / phase / host).glob("*.txt")}
    return netcheck.parse_state(outputs, PLATFORM[host])


# ---------- parsers ----------

def test_iosxr_bgp_summary():
    peers = netcheck.parse_bgp_summary((FIX / "pre/pe1/bgp.txt").read_text())
    assert [p["neighbor"] for p in peers] == ["10.0.21.2", "10.255.0.2"]
    assert peers[0] == {
        "neighbor": "10.0.21.2", "remote_as": "65100", "up_down": "1d01h",
        "state": "Established", "prefixes": 6,
    }


def test_nxos_bgp_summary_idle_peer():
    peers = netcheck.parse_bgp_summary((FIX / "post/leaf1/bgp.txt").read_text())
    states = {p["neighbor"]: p["state"] for p in peers}
    assert states == {"10.0.21.1": "Established", "10.0.23.1": "Idle"}


def test_iosxe_bgp_not_active():
    assert netcheck.parse_bgp_summary("% BGP not active") == []


@pytest.mark.parametrize(
    "host,expected_up,expected_total",
    [("pe1", 5, 6), ("leaf1", 4, 4), ("ce1", 3, 4)],
)
def test_interfaces_per_platform(host, expected_up, expected_total):
    s = load("pre", host)["summary"]
    assert (s["interfaces_up"], s["interfaces_total"]) == (expected_up, expected_total)


def test_admin_down_detected():
    rows = netcheck.parse_interfaces((FIX / "pre/ce1/interfaces.txt").read_text(), "cisco.ios.ios")
    gi3 = next(r for r in rows if r["name"] == "GigabitEthernet3")
    assert gi3 == {"name": "GigabitEthernet3", "ip": "unassigned", "admin_up": False, "oper_up": False}


def test_isis_neighbors():
    assert load("pre", "pe1")["summary"]["isis_up"] == 1


def test_unknown_platform():
    with pytest.raises(ValueError):
        netcheck.parse_state({}, "junos")


# ---------- pre/post compare ----------

def test_change_window_result_per_device():
    status = {h: netcheck.compare_state(load("pre", h), load("post", h))["status"] for h in PLATFORM}
    assert status == {"pe1": "PASS", "pe2": "FAIL", "leaf1": "FAIL", "leaf2": "PASS", "ce1": "PASS"}


def test_regression_details():
    findings = netcheck.compare_state(load("pre", "pe2"), load("post", "pe2"))["findings"]
    details = {f["detail"] for f in findings if f["severity"] == "fail"}
    assert details == {
        "neighbour 10.0.23.2 (AS 65100) Established -> Idle",
        "GigabitEthernet0/0/0/2 went down",
    }


def test_new_peer_is_info_not_failure():
    result = netcheck.compare_state(load("pre", "ce1"), load("post", "ce1"))
    assert result["status"] == "PASS"
    assert result["findings"][0]["severity"] == "info"


def test_prefix_drop_warns():
    pre = {"bgp": [{"neighbor": "10.0.0.1", "remote_as": "1", "state": "Established", "prefixes": 100}]}
    post = {"bgp": [{"neighbor": "10.0.0.1", "remote_as": "1", "state": "Established", "prefixes": 50}]}
    assert netcheck.compare_state(pre, post, 20)["status"] == "WARN"
    assert netcheck.compare_state(pre, post, 60)["status"] == "PASS"


def test_admin_shut_is_warning():
    pre = {"interfaces": [{"name": "Gi1", "admin_up": True, "oper_up": True}]}
    post = {"interfaces": [{"name": "Gi1", "admin_up": False, "oper_up": False}]}
    assert netcheck.compare_state(pre, post)["status"] == "WARN"


# ---------- compliance ----------

@pytest.mark.parametrize(
    "host,status,failed",
    [
        ("pe1", "PASS", []),
        ("pe2", "PASS", []),
        ("leaf1", "PASS", []),
        ("leaf2", "FAIL", ["MGT-02", "SNMP-01"]),
        ("ce1", "WARN", ["MGT-05", "MGT-06"]),
    ],
)
def test_compliance(host, status, failed):
    config = (FIX / "config" / host / "running_config.txt").read_text()
    result = netcheck.compliance_check(config, RULES[PLATFORM[host]])
    assert result["status"] == status
    assert [r["id"] for r in result["results"] if r["result"] == "FAIL"] == failed


def test_every_rule_is_well_formed():
    for platform, rules in RULES.items():
        ids = [r["id"] for r in rules]
        assert len(ids) == len(set(ids)), platform
        for r in rules:
            assert r["type"] in ("required", "forbidden")
            assert r["severity"] in netcheck.SEVERITY_ORDER


# ---------- backup normalisation ----------

def test_normalize_strips_timestamps():
    cfg = (FIX / "config/pe1/running_config.txt").read_text()
    norm = netcheck.normalize_config(cfg)
    assert "Last configuration change" not in norm
    assert "Building configuration" not in norm
    assert "hostname pe1" in norm
    later = cfg.replace("Thu Nov 26 22:14:05 2026", "Fri Nov 27 08:00:00 2026")
    assert netcheck.normalize_config(later) == norm
