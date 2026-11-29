# 2. vlan: atomic change across switches

VLAN 200 `LAB-DB` on both NX-OS leaves, carried on the vPC peer-link, with an SVI on leaf1.

```text
admin@ncs(config)# services vlan 200 name LAB-DB
admin@ncs(config-vlan-200)# device leaf1 trunk Ethernet 1/49
admin@ncs(config-trunk-Ethernet/1/49)# exit
admin@ncs(config-device-leaf1)# svi ipv4-cidr 172.16.200.2/24
admin@ncs(config-device-leaf1)# exit
admin@ncs(config-vlan-200)# device leaf2 trunk Ethernet 1/49
admin@ncs(config-trunk-Ethernet/1/49)# top

admin@ncs(config)# commit dry-run outformat native
native {
    device {
        name leaf1
        data feature interface-vlan
             vlan 200
              name LAB-DB
             !
             interface Ethernet1/49
              switchport trunk allowed vlan add 200
             exit
             interface Vlan200
              description LAB-DB
              ip address 172.16.200.2/24
              no shutdown
             exit
    }
    device {
        name leaf2
        data vlan 200
              name LAB-DB
             !
             interface Ethernet1/49
              switchport trunk allowed vlan add 200
             exit
    }
}
```

## One device fails: nothing changes anywhere

To show the transaction boundary, leaf2's netsim is stopped before the commit:

```text
$ ncs-netsim stop leaf2

admin@ncs(config)# commit
Aborted: Failed to connect to device leaf2: connection refused: NEDCOM CONNECT: Connection refused
admin@ncs(config)# end
Uncommitted changes found, commit them? [yes/no/CANCEL] no

admin@ncs# show running-config devices device leaf1 config vlan vlan-list 200
% No entries found.
```

leaf1 was not touched, so there is no half-built VLAN to clean up. With Ansible the
same failure leaves leaf1 configured and leaf2 not, and the operator has to work out
what to undo.

```text
$ ncs-netsim start leaf2
admin@ncs(config)# commit label CHG-LAB-0051
Commit complete.
```
