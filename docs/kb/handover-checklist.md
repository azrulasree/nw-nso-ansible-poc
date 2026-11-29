# Handover checklist

The ops team owns the automation when each person can do the following without help.

## Ansible (everyone on shift)

- [ ] Run `make demo` and explain the post-check report
- [ ] Run pre/post checks for a real change and attach `report.md` to the change record ([RB-01](runbooks/RB-01-pre-post-change-checks.md))
- [ ] Take a backup and find the drift flag in `manifest.csv` ([RB-02](runbooks/RB-02-backup-restore.md))
- [ ] Restore one lab device from backup ([RB-02](runbooks/RB-02-backup-restore.md))
- [ ] Run the compliance audit and raise a ticket for each FAIL ([RB-03](runbooks/RB-03-compliance-audit.md))
- [ ] Add a compliance rule and a test for it

## NSO (change engineers)

- [ ] Rebuild the netsim lab from scratch ([02](02-setup-nso-lab.md))
- [ ] Provision a bgp-peer, show the dry-run, commit with a label, roll it back ([RB-04](runbooks/RB-04-nso-provision-rollback.md))
- [ ] Show that a VLAN change across two switches is all-or-nothing
- [ ] Find and fix an out-of-sync device ([RB-05](runbooks/RB-05-nso-out-of-sync.md))
- [ ] Do the same provisioning from Ansible over RESTCONF

## Owners

| Area | Owner |
|---|---|
| Playbooks and compliance rules | Ops automation lead |
| NSO packages and NEDs | NSO developer |
| Credentials and service accounts | Security / AAA team |
