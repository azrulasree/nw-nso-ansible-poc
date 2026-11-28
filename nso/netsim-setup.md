# NSO netsim lab setup

Requires a local NSO install (free evaluation from Cisco DevNet) and the IOS-XR / NX-OS / IOS-XE NEDs.

```bash
source ~/nso/ncsrc
cd nso

# 1. Simulated devices: 2x IOS-XR PE, 2x NX-OS DC leaf, 1x IOS-XE CE
ncs-netsim create-network $NCS_DIR/packages/neds/cisco-iosxr-cli-7.x 2 xr
ncs-netsim add-to-network $NCS_DIR/packages/neds/cisco-nx-cli-5.x 2 nx
ncs-netsim add-to-network $NCS_DIR/packages/neds/cisco-ios-cli-6.x 1 xe

# 2. NSO runtime pointing at the netsim devices and the bgp-peer package
ncs-setup --netsim-dir ./netsim --dest .
make -C packages/bgp-peer/src

# 3. Start
ncs-netsim start
ncs

# 4. Load device configs into NSO
ncs_cli -u admin -C <<'EOF'
devices sync-from
show devices list
EOF
```

NED folder names depend on your NSO version; check `ls $NCS_DIR/packages/neds/`.

## Rollback demo

```
config
services bgp-peer TEST device xr0 local-as 65000 neighbor-ip 192.0.2.9 remote-as 65199
commit dry-run outformat native   # shows exact CLI NSO will send
commit
exit
show configuration commit list    # find the commit id
rollback configuration <id>        # removes the neighbour from the device
commit
```
