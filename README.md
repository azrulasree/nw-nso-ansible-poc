# NSO vs Ansible: SP network automation PoC

[![ci](https://github.com/azrulasree/nw-nso-ansible-poc/actions/workflows/ci.yml/badge.svg)](https://github.com/azrulasree/nw-nso-ansible-poc/actions/workflows/ci.yml)

Lab rebuild of an automation proof of concept I led for a tier-1 service provider
network: assessing **Cisco NSO** and **Ansible** for multi-vendor config management
across **Cisco IOS-XR, NX-OS and IOS-XE**, ending in a feasibility recommendation to
stakeholders and a knowledge base the ops team took over.

> Sanitised lab version. No customer configuration, hostnames, IP addressing or
> internal documents. All addresses are placeholders (RFC 5737 / RFC 1918), ASNs are
> private, and secrets are `<REDACTED>`.

## Impact

| | |
|---|---|
| **~60 min → ~20 min** | Manual pre/post-change checks per device, now automated and reported ([how](docs/results.md)) |
| **3 platforms, 1 workflow** | Same backup, health-check and compliance playbooks for IOS-XR, NX-OS and IOS-XE |
| **1-command rollback** | NSO services with dry-run of the exact device CLI, all-or-nothing commits, and `rollback selective` |
| **Recommendation delivered** | NSO vs Ansible compared on rollback safety, scale, multi-vendor and operational effort ([findings](docs/comparison.md), [recommendation](docs/recommendation.md)) |
| **Handed over** | Setup guides, playbook library, 5 runbooks and a handover checklist ([knowledge base](docs/kb/README.md)) |

## What I built

| | Where to look |
|---|---|
| Ansible playbooks: config **backup** with drift detection, **pre/post-change health checks** that fail on regression, **compliance audit** against a hardening baseline, restore | [`ansible/playbooks/`](ansible/playbooks/) |
| A small Python check engine (CLI parsers for 3 platforms, pre/post diff, compliance rules), used by the playbooks as filters and covered by unit tests | [`ansible/filter_plugins/netcheck.py`](ansible/filter_plugins/netcheck.py), [`tests/`](tests/) |
| Cisco NSO with NEDs for IOS-XR, NX-OS and IOS-XE, and **service packages** for **interface**, **VLAN** and **BGP neighbour** provisioning (YANG + templates, one Python service) | [`nso/packages/`](nso/packages/) |
| **Dry-run, commit and rollback** walkthroughs, including an atomic multi-device failure and out-of-band drift repair | [`nso/examples/`](nso/examples/README.md) |
| Ansible driving NSO over RESTCONF, and an end-to-end gated change (pre-check, backup, NSO commit, post-check) | [`nso_provision.yml`](ansible/playbooks/nso_provision.yml), [`change.yml`](ansible/playbooks/change.yml) |
| Comparison, recommendation and results write-ups | [`docs/`](docs/) |

## Architecture

```mermaid
flowchart LR
  eng(["Engineer /<br/>change ticket"])
  subgraph ansible["Ansible"]
    pb["backup · pre/post check<br/>compliance · restore"]
    rep[("reports +<br/>backups")]
  end
  subgraph nso["Cisco NSO"]
    svc["Services<br/>interface · VLAN · BGP"]
    cdb[("CDB +<br/>rollback files")]
    ned["NEDs"]
  end
  subgraph lab["Lab network"]
    xr["pe1 · pe2<br/>IOS-XR core"]
    nx["leaf1 · leaf2<br/>NX-OS DC"]
    xe["ce1<br/>IOS-XE CE"]
  end
  eng --> pb
  eng --> svc
  pb -- "read-only SSH" --> lab
  pb -- "RESTCONF<br/>dry-run · commit · rollback" --> svc
  svc --> cdb --> ned -- "config, one transaction" --> lab
  pb --> rep
```

Ansible does the read-only, high-volume work. NSO makes the config changes, because it
can preview, commit atomically and roll back. Topology, addressing and the gated change
sequence: [docs/architecture.md](docs/architecture.md).

## NSO vs Ansible at a glance

| Criterion | Cisco NSO | Ansible | Better fit |
|---|---|---|---|
| Rollback safety | Dry-run of exact CLI, atomic multi-device commit, one-command rollback | No native rollback; restore from backup per device | **NSO** |
| Scale | Transactions, commit queues, drift detection against CDB | Fast parallel read-only runs, stateless | **NSO** for changes, **Ansible** for checks |
| Multi-vendor | One service model across NEDs (licensed) | Free collections, one task block per platform | **NSO** for consistency, **Ansible** for cost |
| Operational effort | YANG, templates and an NSO platform to run | YAML and Jinja2; the ops team can own it | **Ansible** |

**Recommendation:** Ansible first for backups, checks and audits (quick, low risk, no
licence); NSO for repeatable service provisioning where rollback matters; Ansible
calling NSO's API so operators keep one front end. Full detail with evidence for every
row: [docs/comparison.md](docs/comparison.md).

## Try it without a lab

Every playbook can run against recorded device output, so the full workflow works on a
laptop and in CI.

```bash
python3 -m venv .venv && . .venv/bin/activate
make deps     # Python tools + Cisco Ansible collections
make demo     # pre-check, post-check, compliance, backup on 5 recorded devices
make test     # unit tests for the parsers, compliance engine and NSO helpers
make lint     # yamllint, ansible-lint (production profile), YANG and XML checks
```

The demo change adds an eBGP session (pe1 to ce1) while a link between pe2 and leaf1
drops. The post-check catches it and fails those two devices:

| Device | Platform | BGP established (pre → post) | Interfaces up (pre → post) | Result |
|---|---|---|---|---|
| ce1 | IOS-XE | 0/0 → 1/1 | 3 → 3 | PASS |
| leaf1 | NX-OS | 2/2 → 1/2 | 4 → 3 | **FAIL** |
| leaf2 | NX-OS | 1/1 → 1/1 | 3 → 3 | PASS |
| pe1 | IOS-XR | 2/2 → 3/3 | 5 → 5 | PASS |
| pe2 | IOS-XR | 3/3 → 2/3 | 5 → 4 | **FAIL** |

Generated reports: [post-change](docs/examples/post-change-report-CHG-LAB-0042.md) ·
[compliance](docs/examples/compliance-report.md) ·
[backup manifest](docs/examples/backup-manifest.csv)

Against real devices or NSO: [Ansible setup](docs/kb/01-setup-ansible.md) ·
[NSO netsim lab](docs/kb/02-setup-nso-lab.md).

## Repo map

```
ansible/
  playbooks/          backup, pre_post_check, compliance, restore, nso_provision, change
  filter_plugins/     netcheck.py: parsers, pre/post diff, compliance engine
  inventory/          lab.yml (devices), offline.yml (recorded output), group_vars per platform
  vars/               compliance_rules.yml, services/ (NSO service payloads per change)
  fixtures/           recorded show output and configs for 5 lab devices
nso/
  packages/           bgp-peer, l3-interface (Python), vlan: YANG + templates
  examples/           dry-run / commit / rollback / drift walkthroughs
docs/
  comparison.md       NSO vs Ansible findings, with evidence
  recommendation.md   feasibility recommendation
  results.md          time saved and what was automated
  architecture.md     topology, control flow, addressing
  kb/                 setup guides, playbook library, service catalogue, runbooks, handover
tests/                pytest for netcheck and the l3-interface helpers
```

## Tech stack

**Orchestration:** Cisco NSO 6.x (YANG service models, XML templates, Python service callbacks, NEDs, netsim, RESTCONF, commit dry-run / rollback)
**Automation:** Ansible (`cisco.iosxr`, `cisco.nxos`, `cisco.ios`, `ansible.netcommon`), Jinja2, Python 3
**Network:** Cisco IOS-XR, NX-OS, IOS-XE · BGP · IS-IS · VLAN / trunking · SNMPv3 · TACACS+
**Quality:** pytest, ansible-lint (production profile), yamllint, pyang, xmllint, GitHub Actions
