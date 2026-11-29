# RB-05 NSO out of sync

| | |
|---|---|
| When | `check-sync` shows `out-of-sync`, or a commit fails with "out of sync" |
| Who | Change engineer with NSO access |
| Changes devices | Only if you choose to re-deploy |

## 1. See what differs

```text
admin@ncs# devices device pe1 compare-config
```

Lines with `-` are in NSO but not on the device; `+` are on the device but not in NSO.

## 2. Decide which side is right

| The difference is... | Do this |
|---|---|
| An approved change made outside NSO (e.g. an emergency fix) | `devices device pe1 sync-from`: NSO accepts the device's config |
| An unapproved change, or a service's config was removed | `devices device pe1 sync-from`, then `services <service> <name> re-deploy dry-run { outformat native }`, then `re-deploy` to put back what the service owns |
| Not sure | Stop. Ask the change owner. Do not `sync-to`: it overwrites the device with NSO's copy |

## 3. Confirm

```text
admin@ncs# devices device pe1 check-sync
result in-sync
```

Record what was found and why it happened. Repeated drift on the same device means
someone is still changing it by hand; raise it with the team lead.

Walkthrough: [04-out-of-band-change.md](../../../nso/examples/04-out-of-band-change.md).
