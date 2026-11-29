# 3. l3-interface: validation before anything is sent

The service model rejects bad input inside NSO, before any device is contacted.

## YANG catches it

```text
admin@ncs(config)# services l3-interface pe1-gi4 device pe1 if-type GigabitEthernet if-id 0/0/0/4 ipv4-address 10.0.41.1 prefix-length 32
admin@ncs(config-l3-interface-pe1-gi4)# commit dry-run
Aborted: 'services l3-interface pe1-gi4 prefix-length': /32 is only allowed on loopbacks
```

## Python catches what YANG can't

The Python callback checks the interface type against the device's NED and that the
address is a usable host address:

```text
admin@ncs(config)# services l3-interface leaf1-gi1 device leaf1 if-type GigabitEthernet if-id 1/5 ipv4-address 10.0.51.1 prefix-length 30
admin@ncs(config-l3-interface-leaf1-gi1)# commit dry-run
Aborted: Python cb_create error. GigabitEthernet is not valid on cisco-nx devices (use one of: Ethernet, Loopback)

admin@ncs(config)# services l3-interface pe1-gi4 device pe1 if-type GigabitEthernet if-id 0/0/0/4 ipv4-address 10.0.41.0 prefix-length 30
admin@ncs(config-l3-interface-pe1-gi4)# commit dry-run
Aborted: Python cb_create error. 10.0.41.0/30 is the network or broadcast address of 10.0.41.0/30
```

## Valid input: same service, three platforms, three syntaxes

```text
admin@ncs(config)# services l3-interface pe1-gi4 device pe1 if-type GigabitEthernet if-id 0/0/0/4 ipv4-address 10.0.41.1 prefix-length 30 mtu 9216 description CORE:pe3
admin@ncs(config)# services l3-interface leaf1-e15 device leaf1 if-type Ethernet if-id 1/5 ipv4-address 10.0.51.1 prefix-length 30 description CORE:pe3
admin@ncs(config)# commit dry-run outformat native
native {
    device {
        name leaf1
        data interface Ethernet1/5
              no switchport
              description CORE:pe3
              ip address 10.0.51.1/30
              no shutdown
             exit
    }
    device {
        name pe1
        data interface GigabitEthernet0/0/0/4
              description CORE:pe3
              mtu 9216
              ipv4 address 10.0.41.1 255.255.255.252
              no shutdown
             exit
    }
}
```

The helpers behind these checks are unit tested in `tests/test_l3_interface.py`.
