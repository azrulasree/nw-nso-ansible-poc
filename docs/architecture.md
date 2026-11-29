# Architecture

## Lab topology

The lab mirrors the shape of a service provider network at small scale: an IS-IS/iBGP
core on IOS-XR, a data centre pair on NX-OS, and a customer edge on IOS-XE. In NSO
the same five devices exist as `ncs-netsim` simulations; with Ansible they are
virtual routers (XRv 9000, Nexus 9000v, Catalyst 8000v) on a hypervisor.

```mermaid
flowchart TB
  subgraph core["SP core · AS 65000 · IS-IS L2 + iBGP"]
    pe1["pe1<br/>IOS-XR"]
    pe2["pe2<br/>IOS-XR"]
    pe1 ---|"Gi0/0/0/0 · 10.0.12.0/30"| pe2
  end
  subgraph dc["Data centre · AS 65100"]
    leaf1["leaf1<br/>NX-OS"]
    leaf2["leaf2<br/>NX-OS"]
    leaf1 ===|"vPC peer-link · VLAN 100"| leaf2
  end
  ce1["ce1<br/>IOS-XE · AS 65201<br/>customer edge"]
  pe1 ---|"eBGP · 10.0.21.0/30"| leaf1
  pe2 ---|"eBGP · 10.0.22.0/30"| leaf2
  pe2 ---|"eBGP · 10.0.23.0/30"| leaf1
  pe1 -.-|"eBGP · 10.0.31.0/30<br/>added by CHG-LAB-0042"| ce1
```

## Control plane: who talks to what

```mermaid
flowchart LR
  eng(["Engineer / change ticket"])
  subgraph ctl["Automation host · 198.51.100.6"]
    ans["Ansible<br/>playbooks + netcheck filters"]
    rep[("reports/<br/>backups/")]
  end
  subgraph orch["NSO · 198.51.100.5"]
    api["RESTCONF / CLI"]
    svc["Service packages<br/>bgp-peer · l3-interface · vlan"]
    cdb[("CDB<br/>config + rollback files")]
    ned["NEDs<br/>iosxr · nx · ios"]
    api --> svc --> cdb --> ned
  end
  dev["pe1 pe2 leaf1 leaf2 ce1"]
  eng --> ans
  eng --> api
  ans -- "SSH: show commands, backups, audits (read-only)" --> dev
  ans -- "RESTCONF: dry-run, commit, rollback" --> api
  ned -- "SSH CLI: config changes" --> dev
  ans --> rep
```

Ansible does the read-only work (backup, health checks, compliance). Config changes for
services go through NSO, either from the NSO CLI or from Ansible over RESTCONF
(`playbooks/nso_provision.yml`). Each tool does the job it is best at, which is the
recommendation in [recommendation.md](recommendation.md).

## Gated change flow

```mermaid
sequenceDiagram
  participant E as Engineer
  participant A as Ansible
  participant N as NSO
  participant D as Devices
  E->>A: change.yml -e change_id=CHG-LAB-0042
  A->>D: pre-check (BGP, interfaces, IS-IS)
  A->>D: backup running config
  A->>N: PATCH services?dry-run=native
  N-->>A: exact CLI per device (into change record)
  A->>N: PATCH services?label=CHG-LAB-0042
  N->>D: one transaction, all devices or none
  N-->>A: rollback id
  A->>D: post-check, diff against pre
  alt regression found
    A-->>E: FAIL + report.md
    E->>N: rollback (one command)
  else clean
    A-->>E: PASS + report.md
  end
```

## Lab addressing (placeholders)

| Range | Use |
|---|---|
| `198.51.100.0/24` (RFC 5737) | Management: devices `.11-.31`, NSO `.5`, automation host `.6`, TACACS `.40`, syslog `.50`, NTP `.60-.61` |
| `10.255.0.0/16` | Loopbacks: core `10.255.0.x`, DC `10.255.1.x`, CE `10.255.2.x` |
| `10.0.0.0/16` | Point-to-point links, `/30` per link |
| `172.16.100.0/24` | DC VLAN 100 |
| AS 65000 / 65100 / 65201 | Core / DC / customer (private ASNs) |

No production addressing, hostnames, ASNs or configuration were used anywhere in this repo.
