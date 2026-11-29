# Fixtures

Recorded-style `show` output and running configs for the five lab devices, used for
offline runs (`make demo`) and unit tests. All addressing is placeholder data:
`198.51.100.0/24` (RFC 5737) for management, `10.0.0.0/8` for lab links and loopbacks,
private ASNs (64512-65534). Secrets are replaced with `<REDACTED>`.

| Set | What it represents |
|---|---|
| `pre/<host>/`  | Device state before change `CHG-LAB-0042` |
| `post/<host>/` | State after the change: the new pe1 to ce1 eBGP session is up, and the pe2 to leaf1 link has dropped (the post-check is expected to catch this) |
| `config/<host>/running_config.txt` | Running configs for backup and compliance runs. leaf2 and ce1 have deliberate compliance gaps |
