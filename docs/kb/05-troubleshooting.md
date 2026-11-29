# 05. Troubleshooting

## Ansible

| Symptom | Likely cause | Fix |
|---|---|---|
| `unable to open shell` / auth failure | Wrong credentials or AAA | Check `LAB_USER`/`LAB_PASS`; try `ssh` by hand |
| `Host key verification failed` | First connection | `ssh <device>` once and accept the key |
| `command timeout triggered` | Long output on a big device | Raise `command_timeout` in `ansible.cfg` |
| Post-check FAIL but the network looks fine | A neighbour was intentionally removed in the change | Confirm with the change plan; the report lists exactly which neighbour |
| Post-check can't find `-pre.json` | Pre-check not run or different `change_id` | Run the pre phase with the same `change_id` |
| Parsed state is empty for a device | New software release changed the output format | Save the output to `fixtures/`, add a test, adjust the regex in `netcheck.py` |

## NSO

| Symptom | Likely cause | Fix |
|---|---|---|
| Package `oper-status` not `up` | Compile error or wrong NSO version | `show packages package <p> oper-status error-info`; rebuild with `make -C packages/<p>/src` |
| `l3-interface` Python error on load | Python VM can't import the package | `tail logs/ncs-python-vm-l3-interface.log` |
| Commit fails `out of sync` | Someone changed the device outside NSO | [RB-05](runbooks/RB-05-nso-out-of-sync.md) |
| Dry-run shows nothing for a device | Template namespace doesn't match the device's NED | Check `show devices device <d> device-type`; compare with `display xml-template` output |
| `Failed to connect to device` | netsim stopped or device unreachable | `ncs-netsim is-alive`; `devices device <d> connect` |
