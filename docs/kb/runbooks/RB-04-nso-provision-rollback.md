# RB-04 Provision a service with NSO, and roll it back

| | |
|---|---|
| When | Interface, VLAN or BGP neighbour turn-ups and changes |
| Who | Change engineer with NSO access |
| Changes devices | **Yes** |

## 1. Prepare

- Pre-check and backup the devices in scope ([RB-01](RB-01-pre-post-change-checks.md)).
- Make sure NSO is in sync with them:
  ```text
  admin@ncs# devices device pe1 check-sync
  ```
  If `out-of-sync`, go to [RB-05](RB-05-nso-out-of-sync.md) first.

## 2. Dry-run and attach to the change record

From the NSO CLI:

```text
admin@ncs# config
admin@ncs(config)# services bgp-peer pe1-ce1-CUST-A device pe1 local-as 65000 neighbor-ip 10.0.31.2 remote-as 65201 description CUST-A:ce1
admin@ncs(config)# commit dry-run outformat native
```

Or from Ansible:

```bash
ansible-playbook playbooks/nso_provision.yml -e service_file=vars/services/CHG-1234.yml
```

Check the output only touches the devices and lines in the change plan.

## 3. Commit with the change id as label

```text
admin@ncs(config)# commit label CHG-1234 comment "eBGP pe1-ce1 CUST-A"
```

Or: `ansible-playbook playbooks/nso_provision.yml -e service_file=vars/services/CHG-1234.yml -e change_id=CHG-1234 -e commit=true`

Note the rollback id: `show configuration commit list | tab`.

## 4. Post-check ([RB-01](RB-01-pre-post-change-checks.md))

## 5. Roll back if needed

| Situation | Command |
|---|---|
| Undo this change only | `rollback selective <id>` then `commit label CHG-1234-BACKOUT` |
| Remove the service completely | `no services bgp-peer pe1-ce1-CUST-A` then `commit` |
| From Ansible | `ansible-playbook playbooks/nso_provision.yml -e rollback_id=<id>` |

Always `commit dry-run outformat native` before committing the rollback, then run the
post-check again.
