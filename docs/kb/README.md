# Automation knowledge base

Written for the operations team taking over the automation. Start at the top.

## Setup guides

| | Guide |
|---|---|
| 01 | [Set up the Ansible control host](01-setup-ansible.md) |
| 02 | [Build the NSO netsim lab](02-setup-nso-lab.md) |

## Reference

| | |
|---|---|
| 03 | [Playbook library](03-playbook-library.md): what each playbook does, inputs, outputs |
| 04 | [NSO service catalogue](04-nso-service-catalogue.md): each service, its fields and an example |
| 05 | [Troubleshooting](05-troubleshooting.md) |

## Runbooks

| ID | Runbook | When |
|---|---|---|
| RB-01 | [Pre/post-change checks](runbooks/RB-01-pre-post-change-checks.md) | Every change window |
| RB-02 | [Config backup and restore](runbooks/RB-02-backup-restore.md) | Nightly, before changes, recovery |
| RB-03 | [Compliance audit](runbooks/RB-03-compliance-audit.md) | Weekly, after audits find gaps |
| RB-04 | [Provision a service with NSO](runbooks/RB-04-nso-provision-rollback.md) | Interface, VLAN, BGP neighbour turn-ups and back-outs |
| RB-05 | [NSO out of sync](runbooks/RB-05-nso-out-of-sync.md) | `check-sync` reports a device out of sync |

## Handover

[Handover checklist](handover-checklist.md): what the ops team should be able to do on their own.
