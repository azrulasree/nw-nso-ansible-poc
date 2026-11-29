# 03. Playbook library

All playbooks run from `ansible/`. Add `-i inventory/offline.yml` to run against
recorded output instead of devices. Use `-l <device|group>` to limit scope.

| Playbook | Changes devices? | Purpose |
|---|---|---|
| [`pre_post_check.yml`](../../ansible/playbooks/pre_post_check.yml) | No | Snapshot health before a change, diff after it, fail on regression |
| [`backup.yml`](../../ansible/playbooks/backup.yml) | No | Save running configs with checksums and a drift flag |
| [`compliance.yml`](../../ansible/playbooks/compliance.yml) | No | Audit configs against the hardening baseline |
| [`restore.yml`](../../ansible/playbooks/restore.yml) | **Yes** | Replace one device's config from a backup |
| [`nso_provision.yml`](../../ansible/playbooks/nso_provision.yml) | Through NSO | Dry-run, commit or roll back NSO services over RESTCONF |
| [`change.yml`](../../ansible/playbooks/change.yml) | Through NSO | Pre-check, backup, NSO commit, post-check in one run |

## pre_post_check.yml

| Input | Default | Meaning |
|---|---|---|
| `phase` | `pre` | `pre` or `post` |
| `change_id` | `ADHOC` | Folder name under `reports/`; use the ticket number |
| `prefix_drop_pct` | `20` | WARN if a neighbour's prefixes drop by more than this |

What is checked per platform:

| | IOS-XR | NX-OS | IOS-XE |
|---|---|---|---|
| BGP | `show bgp ipv4 unicast summary` | `show ip bgp summary` | `show ip bgp summary` |
| Interfaces | `show ipv4 interface brief` | `show ip interface brief` | `show ip interface brief` |
| IGP | `show isis neighbors` | - | - |

Result rules: **FAIL** if an Established BGP neighbour is no longer Established, an
up interface went down (not admin-shut), or IS-IS adjacencies dropped. **WARN** for
prefix drops above the threshold or an interface that was admin-shut. New neighbours
and interfaces are listed as INFO.

Outputs in `reports/<change_id>/`: `<device>-pre.txt|json`, `<device>-post.txt|json`, `report.md`.
Example: [post-change report](../examples/post-change-report-CHG-LAB-0042.md).

## backup.yml

No inputs. Writes `backups/<timestamp>/<device>.cfg`, `manifest.csv` and updates
`backups/latest/`. The checksum ignores lines that change on every `show run`
(timestamps, byte counts), so `changed_since_last_backup=true` means a real change.
Example: [manifest](../examples/backup-manifest.csv).

## compliance.yml

| Input | Default | Meaning |
|---|---|---|
| `enforce` | `false` | `true` fails devices with high/critical failures (for scheduled jobs and CI) |

Rules are in [`vars/compliance_rules.yml`](../../ansible/vars/compliance_rules.yml):
SSH v2, Telnet off, NTP, remote syslog, banner, AAA via TACACS+, no default SNMP
communities, SNMPv3 with privacy, and password encryption on IOS-XE.
Example: [compliance report](../examples/compliance-report.md).

## restore.yml

| Input | Required | Meaning |
|---|---|---|
| `-l <device>` | yes | Exactly one device |
| `backup_file` | yes | Path to a `.cfg` from `backup.yml` |
| `confirm` | yes | Must be `yes` |

## nso_provision.yml

| Input | Meaning |
|---|---|
| `service_file` | YAML with `nso_services`, e.g. [`vars/services/CHG-LAB-0042.yml`](../../ansible/vars/services/CHG-LAB-0042.yml) |
| `commit` | `true` to commit after the dry-run (default: dry-run only) |
| `change_id` | Used as the NSO commit label and comment |
| `rollback_id` | Roll back that NSO commit instead of provisioning |

Environment: `NSO_URL`, `NSO_USER`, `NSO_PASS`.
