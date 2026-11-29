# NSO service packages

| Package | What it provisions | Platforms | Type |
|---|---|---|---|
| [`bgp-peer`](packages/bgp-peer) | eBGP neighbour with max-prefix (and route-policies on XR) | IOS-XR, NX-OS, IOS-XE | Template |
| [`l3-interface`](packages/l3-interface) | Routed interface: IPv4, MTU, description, admin state | IOS-XR, NX-OS, IOS-XE | Python + template |
| [`vlan`](packages/vlan) | VLAN on many switches in one transaction, trunks, NX-OS SVI | NX-OS, IOS-XE | Template |

Each package is a YANG service model (`src/yang/`) and an XML template (`templates/`)
with one block per NED namespace, so one service definition drives three CLI dialects.

- Build the lab: [docs/kb/02-setup-nso-lab.md](../docs/kb/02-setup-nso-lab.md)
- Field reference: [docs/kb/04-nso-service-catalogue.md](../docs/kb/04-nso-service-catalogue.md)
- Dry-run, commit, rollback walkthroughs: [examples/](examples/README.md)

```bash
make all     # compile all packages (needs NSO)
make lint    # pyang + xmllint, no NSO needed (uses stub modules in test/yang-stubs)
```
