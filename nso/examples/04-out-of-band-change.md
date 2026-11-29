# 4. Out-of-band change: detect and repair

Someone edits pe1 by hand and removes the CUST-A neighbour's max-prefix.

```text
RP/0/RP0/CPU0:pe1(config)# router bgp 65000 neighbor 10.0.31.2 address-family ipv4 unicast no maximum-prefix
RP/0/RP0/CPU0:pe1(config)# commit
```

## Detect

```text
admin@ncs# devices check-sync
sync-result {
    device ce1
    result in-sync
}
sync-result {
    device pe1
    result out-of-sync
    info got: 7f3c... expected: 91ab...
}
...

admin@ncs# devices device pe1 compare-config
diff
 devices {
     device pe1 {
         config {
             router {
                 bgp {
                     bgp-no-instance 65000 {
                         neighbor 10.0.31.2 {
                             address-family {
                                 ipv4 {
                                     unicast {
-                                        maximum-prefix {
-                                            max-prefix-limit 1000;
-                                            threshold 75;
-                                        }
```

## Repair

Pull the device's view into NSO, then re-deploy the service so it puts back what it owns:

```text
admin@ncs# devices device pe1 sync-from
result true
admin@ncs# services bgp-peer pe1-ce1-CUST-A re-deploy dry-run { outformat native }
native {
    device {
        name pe1
        data router bgp 65000
              neighbor 10.0.31.2
               address-family ipv4 unicast
                maximum-prefix 1000 75
               exit
              exit
             exit
    }
}
admin@ncs# services bgp-peer pe1-ce1-CUST-A re-deploy
```

The Ansible side finds the same drift from the backup checksum (`backup.yml` writes
`changed_since_last_backup=true` in the manifest) and the compliance audit, but it
has no record of which service owned the missing lines.
