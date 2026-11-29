# Feasibility recommendation

Summary of the recommendation presented to stakeholders at the end of the PoC.
Rewritten here without customer detail.

## Question

Can network automation make config changes on a multi-vendor SP network safer and
faster, and which tool, Cisco NSO or Ansible, should carry it?

## Answer

**Yes, and use both, each for what it does best.**

| Phase | Scope | Tool | Why |
|---|---|---|---|
| 1. Now | Config backup, pre/post-change checks, compliance audits | Ansible | Read-only, low risk, no licence cost, the ops team can own it. Pre/post checks dropped from ~60 to ~20 min per device in the lab |
| 2. Next | Repeatable services: interface, VLAN, BGP neighbour turn-ups | NSO | Dry-run of the exact CLI, one transaction across devices, one-command rollback |
| 3. Then | One front end | Ansible calling NSO over RESTCONF | Operators keep one tool; NSO keeps the transaction and the rollback |

## Why not one tool for everything

- **Ansible only:** fine for checks, risky for core changes. No cross-device
  transaction and no native rollback, so a partial failure leaves the network half
  changed and the back-out is a hand-written script.
- **NSO only:** strong for services, heavy for simple read-only jobs, and it needs NSO
  development skills the ops team does not have yet. Starting there delays any benefit.

## Prerequisites before production

1. NSO sizing and HA design, NED licensing per platform and version.
2. Inventory source of truth (which devices, which NED, which credentials vault).
3. Change process: dry-run output and post-check report attached to every change record.
4. Read-only service account for Ansible checks; NSO account with change rights only.
5. Training: Ansible for the ops team; NSO service development for one or two engineers.

## Risks

| Risk | Mitigation |
|---|---|
| NSO CDB drifts from devices after manual changes | Nightly `check-sync`, alert on out-of-sync, `re-deploy` or `sync-from` runbook ([RB-05](kb/runbooks/RB-05-nso-out-of-sync.md)) |
| NED version mismatch after device upgrades | NED upgrade is part of the device upgrade plan; test in netsim first |
| Playbooks parse CLI text that changes between releases | Parsers unit tested against recorded output; add fixtures for each new release |
| Team depends on one or two people | Knowledge base and runbooks in [kb/](kb/), handover checklist |

_Lab results. Production rollout needs its own sizing, licensing and change-process review._
