# 1. bgp-peer: dry-run, commit, rollback

Change `CHG-LAB-0042`: eBGP between pe1 (IOS-XR, AS 65000) and a new customer CE,
ce1 (IOS-XE, AS 65201). Two service instances, one transaction.

## Configure the service (nothing is sent yet)

```text
admin@ncs# config
admin@ncs(config)# services bgp-peer pe1-ce1-CUST-A device pe1 local-as 65000 neighbor-ip 10.0.31.2 remote-as 65201 description CUST-A:ce1
admin@ncs(config-bgp-peer-pe1-ce1-CUST-A)# top
admin@ncs(config)# services bgp-peer ce1-pe1-CUST-A device ce1 local-as 65201 neighbor-ip 10.0.31.1 remote-as 65000 description WAN:pe1
admin@ncs(config-bgp-peer-ce1-pe1-CUST-A)# top
```

## Dry-run: the exact CLI each device will receive

```text
admin@ncs(config)# commit dry-run outformat native
native {
    device {
        name ce1
        data router bgp 65201
              neighbor 10.0.31.1 remote-as 65000
              neighbor 10.0.31.1 description WAN:pe1
              address-family ipv4 unicast
               neighbor 10.0.31.1 activate
               neighbor 10.0.31.1 maximum-prefix 1000 75
              exit-address-family
             !
    }
    device {
        name pe1
        data router bgp 65000
              neighbor 10.0.31.2
               remote-as 65201
               description CUST-A:ce1
               address-family ipv4 unicast
                route-policy PASS-ALL in
                route-policy PASS-ALL out
                maximum-prefix 1000 75
               exit
              exit
             exit
    }
}
```

This output goes into the change record before the window. Reviewers approve the
actual commands, not a description of them.

## Commit with a label

```text
admin@ncs(config)# commit label CHG-LAB-0042 comment "eBGP pe1-ce1 CUST-A"
Commit complete.
admin@ncs(config)# end
admin@ncs# show configuration commit list | tab
SNo.   ID     User   Client  Time Stamp           Label         Comment
~~~~~  ~~~~~  ~~~~~  ~~~~~~  ~~~~~~~~~~~~~~~~~~~  ~~~~~~~~~~~~  ~~~~~~~~~~~~~~~~~~~
10042  10042  admin  cli     2026-11-27 09:18:40  CHG-LAB-0042  eBGP pe1-ce1 CUST-A
10041  10041  admin  cli     2026-11-26 22:16:52  -             base config
```

Both devices were changed in one transaction. If ce1 had rejected its part, pe1
would not have been changed either (see walkthrough 2).

## What did the service touch?

```text
admin@ncs# services bgp-peer pe1-ce1-CUST-A get-modifications
cli {
    local-node {
        data  devices {
                  device pe1 {
                      config {
                          router {
                              bgp {
                                  bgp-no-instance 65000 {
             +                        neighbor 10.0.31.2 {
             +                            remote-as 65201;
             +                            description CUST-A:ce1;
             ...
```

## Roll back

Three ways, from narrowest to widest:

```text
# a) Delete the service: NSO removes exactly what this service created and nothing else
admin@ncs(config)# no services bgp-peer pe1-ce1-CUST-A
admin@ncs(config)# commit dry-run outformat native
native {
    device {
        name pe1
        data router bgp 65000
              no neighbor 10.0.31.2
             exit
    }
}

# b) Undo one specific commit, leaving later commits alone
admin@ncs(config)# rollback selective 10042
admin@ncs(config)# commit label CHG-LAB-0042-BACKOUT

# c) From Ansible, over RESTCONF (see ansible/playbooks/nso_provision.yml)
$ ansible-playbook playbooks/nso_provision.yml -e rollback_id=10042
```

The back-out is generated from what was committed, so it is never a hand-written
reverse script. On the Ansible side the equivalent is `restore.yml`, which replaces
the whole device config from a backup, one device at a time.
