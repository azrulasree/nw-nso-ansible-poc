# 02. Build the NSO netsim lab

Builds the same five devices as the Ansible lab, simulated with `ncs-netsim`.

## Requirements

- Cisco NSO 6.x local install (free evaluation from Cisco DevNet)
- NEDs: `cisco-iosxr-cli`, `cisco-nx-cli`, `cisco-ios-cli`
- Java and Python 3 (for NSO and the l3-interface Python service)

NED folder names depend on the NSO and NED version; check `ls $NCS_DIR/packages/neds/`
and adjust the paths below.

## Build

```bash
source ~/nso/ncsrc
cd nso

XR=$NCS_DIR/packages/neds/cisco-iosxr-cli-7.52
NX=$NCS_DIR/packages/neds/cisco-nx-cli-5.25
XE=$NCS_DIR/packages/neds/cisco-ios-cli-6.106

# 1. Simulated devices, named like the real lab
ncs-netsim --dir netsim create-device $XR pe1
ncs-netsim --dir netsim add-device    $XR pe2
ncs-netsim --dir netsim add-device    $NX leaf1
ncs-netsim --dir netsim add-device    $NX leaf2
ncs-netsim --dir netsim add-device    $XE ce1

# 2. NSO runtime that knows the netsim devices and the NEDs
ncs-setup --netsim-dir ./netsim --dest .

# 3. Compile the service packages
make all                      # bgp-peer, l3-interface, vlan

# 4. Start
ncs-netsim --dir netsim start
ncs
```

## Load

```bash
ncs_cli -u admin -C <<'CLI'
devices fetch-ssh-host-keys
devices sync-from
show devices list
packages reload
show packages package oper-status
CLI
```

All three service packages should show `oper-status up`. If not, see
[troubleshooting](05-troubleshooting.md).

## Base config for the demos

The bgp-peer service expects a `PASS-ALL` route-policy on IOS-XR and BGP already
enabled with the local AS. Load it once:

```text
admin@ncs# config
admin@ncs(config)# devices device pe1 config route-policy PASS-ALL "  pass\r\n"
admin@ncs(config)# devices device pe1 config router bgp 65000
admin@ncs(config)# commit label base-config
```

Then follow the walkthroughs in [nso/examples/](../../nso/examples/README.md).

## Reset

```bash
ncs --stop; ncs-netsim --dir netsim stop
ncs-netsim --dir netsim reset      # back to empty device configs
rm -rf ncs-cdb/*.cdb state/* logs/*
```
