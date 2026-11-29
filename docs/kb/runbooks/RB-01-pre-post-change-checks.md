# RB-01 Pre/post-change checks

| | |
|---|---|
| When | Every change window that touches routing, interfaces or services |
| Who | Change engineer |
| Changes devices | No |
| Time | ~20 min per device including review (was ~60 min by hand) |

## Before the window

1. Confirm the devices in scope and the change id (e.g. `CHG-1234`).
2. Check the inventory reaches them:
   ```bash
   cd ansible
   ansible -i inventory/local.yml pe1,ce1 -m ansible.netcommon.cli_command -a "command='show clock'"
   ```

## Pre-check (start of window, before any change)

```bash
ansible-playbook -i inventory/local.yml playbooks/pre_post_check.yml -l pe1,ce1 -e phase=pre -e change_id=CHG-1234
```

Expected: all devices `ok`, files `reports/CHG-1234/<device>-pre.txt|json`.
**Stop** if any device is unreachable or already shows a down BGP neighbour you did
not expect. Fix or note it in the change record first, otherwise the post-check
cannot tell old problems from new ones.

## Backup

```bash
ansible-playbook -i inventory/local.yml playbooks/backup.yml -l pe1,ce1
```

## Make the change

Through NSO ([RB-04](RB-04-nso-provision-rollback.md)) or the approved method.

## Post-check

```bash
ansible-playbook -i inventory/local.yml playbooks/pre_post_check.yml -l pe1,ce1 -e phase=post -e change_id=CHG-1234
```

Open `reports/CHG-1234/report.md`.

| Result | Action |
|---|---|
| PASS | Attach `report.md` to the change record. Close the change |
| WARN | Read each finding. Prefix drops right after a change can be BGP still converging: wait 5 min and run the post phase again |
| FAIL | Compare the finding with the change plan. If it was not planned, roll back ([RB-04](RB-04-nso-provision-rollback.md) for NSO, [RB-02](RB-02-backup-restore.md) otherwise), run the post phase again, and record it |

Example of a FAIL report: [post-change-report-CHG-LAB-0042.md](../../examples/post-change-report-CHG-LAB-0042.md).
