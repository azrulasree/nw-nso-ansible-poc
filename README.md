# nw-nso-ansible-poc

Side-by-side evaluation of **Cisco NSO** and **Ansible** for automating a multi-vendor service provider network (Cisco IOS-XR, NX-OS, IOS-XE).

> **Sanitised lab version.** Everything here runs against NSO `ncs-netsim` simulated devices and lab routers. No customer or employer configuration, hostnames, IP addressing or internal documents are included.

## What it covers

| Use case | NSO | Ansible |
|---|---|---|
| Config backup | NSO CDB is the source of truth; `sync-from` / rollback files | `playbooks/backup.yml` |
| Pre/post-change checks | `check-sync`, `compare-config` | `playbooks/pre_post_check.yml` |
| Compliance audit | NSO compliance reports | `playbooks/compliance.yml` |
| Service provisioning (BGP neighbour) | `bgp-peer` service package, dry-run + commit + rollback | Template push, no native rollback |

## Repo layout

```
nso/
  packages/bgp-peer/     YANG service model + XML template (IOS-XR, NX-OS, IOS-XE)
  netsim-setup.md        Build the simulated network in 5 commands
ansible/
  inventory.example.yml
  playbooks/             backup, pre/post check, compliance
docs/
  comparison.md          NSO vs Ansible findings and recommendation
```

## Quick start: NSO

```bash
# full steps in nso/netsim-setup.md
cd nso && ncs-netsim start && ncs
ncs_cli -u admin -C
  devices sync-from
  config
  services bgp-peer PE1-to-CUST-A device xr0 local-as 65000 neighbor-ip 192.0.2.1 remote-as 65101 description CUST-A
  commit dry-run outformat native
  commit
  rollback configuration      # undo in one step
```

## Quick start: Ansible

```bash
cd ansible
ansible-playbook -i inventory.example.yml playbooks/pre_post_check.yml -e phase=pre
# ...make change...
ansible-playbook -i inventory.example.yml playbooks/pre_post_check.yml -e phase=post
ansible-playbook -i inventory.example.yml playbooks/compliance.yml
```

## Findings

See [docs/comparison.md](docs/comparison.md).

## Skills shown

Cisco NSO (YANG service modelling, XML templates, NEDs, netsim, dry-run / rollback) · Ansible (cisco.iosxr, cisco.nxos, cisco.ios collections) · IOS-XR · NX-OS · BGP · network change automation
