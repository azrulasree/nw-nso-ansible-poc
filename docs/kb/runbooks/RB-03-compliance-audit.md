# RB-03 Compliance audit

| | |
|---|---|
| When | Weekly (scheduled), and before an external audit |
| Who | Ops |
| Changes devices | No |

## Run

```bash
cd ansible
ansible-playbook -i inventory/local.yml playbooks/compliance.yml
```

Report: `reports/compliance/<date>/report.md` ([example](../../examples/compliance-report.md)).

For a scheduled job that should alert, use `-e enforce=true`: the run fails if any
device has a high or critical failure.

## Act on results

| Result | Meaning | Action |
|---|---|---|
| PASS | All rules met | None |
| WARN | Only low/medium rules failed (e.g. banner, password encryption) | Ticket to fix in the next maintenance window |
| FAIL | A high/critical rule failed (e.g. Telnet on, default SNMP community) | Ticket as P2, fix through change control within the agreed SLA |

## Change the baseline

Rules live in `ansible/vars/compliance_rules.yml`. Each rule has an `id`, `severity`,
`type` (`required` or `forbidden`) and a regular expression matched against the
running config. After editing, run `make test` (rule IDs must be unique per
platform, and the fixture devices must still give the expected results).
