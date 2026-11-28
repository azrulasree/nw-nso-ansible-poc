# NSO vs Ansible: findings

Evaluation criteria came from what a service provider operations team needs on change night: can we see exactly what will change, can we undo it fast, and can it scale across vendors.

| Criterion | Cisco NSO | Ansible |
|---|---|---|
| Preview of change | `commit dry-run outformat native` shows the exact CLI per device | `--check --diff`, but depends on module support per platform |
| Rollback | Atomic, one command, across all devices in the transaction | No native rollback; needs a restore playbook from backup |
| Transactions across devices | Yes: all-or-nothing commit | No: partial failure leaves devices half-configured |
| Service lifecycle (create/modify/delete) | Built in through the service model; delete removes everything the service created | Must be written by hand for each change type |
| Out-of-band change detection | `check-sync` / `compare-config` | Diff against last backup |
| Multi-vendor | Via NEDs (licensed per NED) | Via community / vendor collections (free) |
| Learning curve | High: YANG, templates, NSO operations | Low: YAML, Jinja2 |
| Cost | Commercial licence | Open source (AAP optional) |
| Best fit | Repeatable customer services, high-risk core changes | Backups, health checks, audits, one-off bulk changes |

## Recommendation (lab conclusion)
Use both, each for what it does best:
1. **Ansible now** for read-only and low-risk work: backups, pre/post checks, compliance audits. Quick wins with no licence cost.
2. **NSO for service provisioning** where rollback and multi-device transactions matter (e.g. BGP neighbour / L3VPN turn-ups on the core).
3. Let Ansible call NSO's RESTCONF API, so operators keep one front end.

_Lab results only; production adoption needs its own sizing, licensing and change-process review._
