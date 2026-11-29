# NSO vs Ansible: findings

The criteria came from what a service provider operations team needs on change night:
can we see exactly what will change, can we undo it fast, does it hold up across
vendors, and can the team run it day to day.

Each criterion was tested in the lab with the same changes done both ways. The
evidence column points at what in this repo shows it.

## Rollback safety

| | Cisco NSO | Ansible | Evidence |
|---|---|---|---|
| Preview of change | `commit dry-run outformat native` shows the exact CLI per device | `--check --diff`, but support varies by module and platform | [walkthrough 1](../nso/examples/01-bgp-peer-dry-run-commit-rollback.md) |
| Rollback | Automatic rollback file per commit. `rollback selective <id>` undoes one change across every device it touched | No native rollback. Restore from backup per device with a platform-specific replace | [`restore.yml`](../ansible/playbooks/restore.yml) |
| Multi-device transactions | All-or-nothing. If one device rejects, none are changed | Per device. A failure part-way leaves some devices changed | [walkthrough 2](../nso/examples/02-vlan-atomic-multi-device.md) |
| Removing a service | Delete the service; NSO removes exactly what it created (reference counted) | Write and test a separate "remove" playbook for every change type | [walkthrough 1](../nso/examples/01-bgp-peer-dry-run-commit-rollback.md) |
| Input validation | YANG types, ranges and `must` rules, plus Python checks, before the network is touched | Whatever the playbook author adds with `assert` | [walkthrough 3](../nso/examples/03-l3-interface-validation.md) |
| **Verdict** | **NSO** | | |

## Scale

| | Cisco NSO | Ansible | Evidence |
|---|---|---|---|
| Many devices, read-only | Possible, but not what NSO is for | Strong. Parallel forks, simple to schedule | [`pre_post_check.yml`](../ansible/playbooks/pre_post_check.yml) |
| Many devices, config | Commit queues, device groups, one transaction model | Rolling `serial` batches, no shared transaction | |
| Drift detection | `check-sync` / `compare-config` against CDB, per service `re-deploy` | Checksum against last backup, compliance audit | [walkthrough 4](../nso/examples/04-out-of-band-change.md), [`backup.yml`](../ansible/playbooks/backup.yml) |
| State held | CDB is a full copy of every device config, so it has to be kept in sync | Stateless. Nothing to keep in sync | |
| **Verdict** | **NSO** for config at scale | **Ansible** for checks at scale | |

## Multi-vendor support

| | Cisco NSO | Ansible | Evidence |
|---|---|---|---|
| IOS-XR, NX-OS, IOS-XE | One service model, one template, NED per platform | One playbook, `when:` per platform, collection per platform | [`bgp-peer-template.xml`](../nso/packages/bgp-peer/templates/bgp-peer-template.xml) |
| Other vendors | Commercial NEDs for most SP vendors | Vendor and community collections, quality varies | |
| Adding a platform | Add a NED and a template block; the service model and northbound API stay the same | Add tasks and parsers for the new platform | |
| Cost | NEDs licensed per device type | Free (AAP optional) | |
| **Verdict** | **NSO** for consistent services | **Ansible** for cost and breadth | |

## Operational effort

| | Cisco NSO | Ansible | Evidence |
|---|---|---|---|
| Learning curve | High: YANG, XPath templates, NSO operations, CDB sync | Low: YAML and Jinja2; most network engineers start in a day | [kb/01-setup-ansible.md](kb/01-setup-ansible.md) |
| Platform to run | NSO server(s), HA, NED upgrades, backups of CDB | A Linux host with Python | [kb/02-setup-nso-lab.md](kb/02-setup-nso-lab.md) |
| Skills on the ops team | Needs at least one NSO developer | Existing team can own it | |
| Time to first value | Weeks (model, template, test per service) | Days (backup, checks, audit) | |
| **Verdict** | | **Ansible** | |

## Summary

| Criterion | Better fit |
|---|---|
| Rollback safety | NSO |
| Scale | NSO for config changes, Ansible for checks |
| Multi-vendor | NSO for consistency, Ansible for cost |
| Operational effort | Ansible |

The two tools are not competitors for the same job. The recommendation that came out
of this is in [recommendation.md](recommendation.md).
