# NSO walkthroughs

Annotated CLI sessions against the netsim lab (`docs/kb/02-setup-nso-lab.md`).
Output is representative and trimmed for reading; device names and addresses
match the lab plan in [docs/architecture.md](../../docs/architecture.md).

| # | Walkthrough | Shows |
|---|---|---|
| 1 | [bgp-peer: dry-run, commit, rollback](01-bgp-peer-dry-run-commit-rollback.md) | Preview exact device CLI, one transaction across XR + XE, undo in one command |
| 2 | [vlan: atomic change across switches](02-vlan-atomic-multi-device.md) | All-or-nothing commit; one device fails, nothing is changed anywhere |
| 3 | [l3-interface: validation before anything is sent](03-l3-interface-validation.md) | YANG and Python checks reject bad input before the network is touched |
| 4 | [Out-of-band change: detect and repair](04-out-of-band-change.md) | `check-sync`, `compare-config`, `re-deploy` after someone edits a device by hand |
