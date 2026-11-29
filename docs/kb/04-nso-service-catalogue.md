# 04. NSO service catalogue

| Service | Type | Devices per instance | Platforms |
|---|---|---|---|
| [`bgp-peer`](../../nso/packages/bgp-peer) | Template | 1 | IOS-XR, NX-OS, IOS-XE |
| [`l3-interface`](../../nso/packages/l3-interface) | Python + template | 1 | IOS-XR, NX-OS, IOS-XE |
| [`vlan`](../../nso/packages/vlan) | Template | Many (one transaction) | NX-OS, IOS-XE |

## bgp-peer

eBGP neighbour on one device.

| Field | Required | Notes |
|---|---|---|
| `name` | yes | e.g. `pe1-ce1-CUST-A` |
| `device` | yes | Must exist in NSO |
| `local-as`, `remote-as` | yes | Must differ (eBGP only) |
| `neighbor-ip` | yes | IPv4 |
| `description` | no | Up to 80 characters |
| `max-prefix` | no | Default 1000, warning at 75% |
| `route-policy-in/out` | no | IOS-XR only, default `PASS-ALL` (must exist on the device) |

```text
services bgp-peer pe1-ce1-CUST-A device pe1 local-as 65000 neighbor-ip 10.0.31.2 remote-as 65201 description CUST-A:ce1
```

## l3-interface

Routed interface: description, IPv4 address, MTU, admin state. Python works out the
dotted mask for IOS-XR / IOS-XE, and rejects interface types the device's platform
does not have and network/broadcast addresses.

| Field | Required | Notes |
|---|---|---|
| `name`, `device` | yes | |
| `if-type` | yes | `GigabitEthernet`, `TenGigE` (XR), `Ethernet` (NX-OS), `Loopback` |
| `if-id` | yes | `0/0/0/3`, `1/5`, `2` ... |
| `ipv4-address`, `prefix-length` | yes | `/32` only on loopbacks |
| `mtu` | no | 1500-9216, default 1500 |
| `admin-state` | no | `up` (default) or `down` |

One service per interface: two services cannot claim the same interface (`unique`).

## vlan

VLAN on any number of switches, in one transaction. Optional trunk ports and NX-OS SVI.

| Field | Required | Notes |
|---|---|---|
| `vlan-id` | yes | 2-1001, 1006-4094 |
| `name` | yes | Up to 32 characters |
| `device[]` | yes, 1+ | Switch name |
| `device[]/trunk[]` | no | `Ethernet`, `GigabitEthernet` or `Port-channel` + id; adds the VLAN to the allowed list |
| `device[]/svi/ipv4-cidr` | no | NX-OS SVI, e.g. `172.16.200.2/24`; enables `feature interface-vlan` |

```text
services vlan 200 name LAB-DB device leaf1 trunk Ethernet 1/49
services vlan 200 device leaf1 svi ipv4-cidr 172.16.200.2/24
services vlan 200 device leaf2 trunk Ethernet 1/49
```

## Adding a service

1. `ncs-make-package --service-skeleton template <name>` (or `python-and-template`).
2. Configure one example by hand on a netsim device, then get the XML to template from:
   `show running-config devices device <dev> config <path> | display xml-template`
3. Replace the values with `{/leaf}` references, one block per NED namespace.
4. Add the YANG model; run `make -C nso lint` (pyang, offline) and `make -C nso all`.
5. `packages reload`, test with `commit dry-run outformat native`, then add a walkthrough.
