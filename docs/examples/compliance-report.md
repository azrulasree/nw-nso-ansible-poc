# Compliance report: 2026-11-29

3 PASS · 1 WARN · 1 FAIL, across 5 devices.
FAIL means at least one high or critical rule failed. Rules: `ansible/vars/compliance_rules.yml`.

| Device | Platform | Score | Result | Failed rules |
|---|---|---|---|---|
| ce1 | iosxe | 78% | WARN | MGT-05, MGT-06 |
| leaf1 | nxos | 100% | PASS | - |
| leaf2 | nxos | 75% | **FAIL** | MGT-02, SNMP-01 |
| pe1 | iosxr | 100% | PASS | - |
| pe2 | iosxr | 100% | PASS | - |

## Failed checks

| Device | Rule | Severity | Check |
|---|---|---|---|
| ce1 | MGT-05 | low | Login banner |
| ce1 | MGT-06 | medium | Password encryption service |
| leaf2 | MGT-02 | critical | Telnet server disabled |
| leaf2 | SNMP-01 | critical | No default SNMP communities |
