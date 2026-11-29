# RB-02 Config backup and restore

| | |
|---|---|
| When | Nightly (scheduled), before every change, and for recovery |
| Who | Ops / change engineer |
| Changes devices | Backup: no. Restore: **yes** |

## Backup

```bash
cd ansible
ansible-playbook -i inventory/local.yml playbooks/backup.yml
```

Check `backups/<timestamp>/manifest.csv`. `changed_since_last_backup=true` on a device
with no approved change means someone changed it out of process: diff it and raise it.

```bash
diff <(grep -v '^!!' backups/<old>/pe1.cfg) <(grep -v '^!!' backups/latest/pe1.cfg)
```

Schedule nightly with cron or AWX/AAP, for example `0 2 * * *`.

## Restore one device

Only with an approved change or during an incident with the incident lead's approval.

1. Pick the file: the last backup taken before the problem started.
2. Pre-check the device ([RB-01](RB-01-pre-post-change-checks.md)) so you can compare afterwards.
3. Restore:
   ```bash
   ansible-playbook -i inventory/local.yml playbooks/restore.yml -l pe1 \
     -e backup_file=backups/20261127-020000/pe1.cfg -e confirm=yes
   ```
4. Post-check the device and attach the report.

| Platform | How the restore works | Notes |
|---|---|---|
| IOS-XR | `commit replace` with the backup | Atomic on the box; XR keeps its own commit history too (`rollback configuration last 1`) |
| NX-OS | Copy to `bootflash:`, `configure replace` | Check `show config-replace log exec` on failure |
| IOS-XE | Copy to `flash:`, `configure replace ... force` | Archive must be enabled for rollback on failure |

For devices whose config is managed by NSO, restore through NSO instead
([RB-04](RB-04-nso-provision-rollback.md) or [RB-05](RB-05-nso-out-of-sync.md)), otherwise
NSO will see the device as out of sync.
