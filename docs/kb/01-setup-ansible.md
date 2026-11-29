# 01. Set up the Ansible control host

## Requirements

- Linux or macOS with Python 3.10+
- SSH reachability to the device management addresses
- A read-only device account for checks and backups (a change account only for `restore.yml`)

## Install

```bash
git clone https://github.com/azrulasree/nw-nso-ansible-poc.git
cd nw-nso-ansible-poc
python3 -m venv .venv && . .venv/bin/activate
make deps          # pip tools + cisco.iosxr / cisco.nxos / cisco.ios / ansible.netcommon
```

## Check it works without a lab

```bash
make demo          # runs every playbook against recorded output in ansible/fixtures/
```

You should see the post-check fail on `pe2` and `leaf1` (that failure is injected on
purpose) and reports appear under `ansible/reports/`.

## Point it at real devices

1. Copy `ansible/inventory/lab.yml` to `ansible/inventory/local.yml` (git-ignored) and set the `ansible_host` addresses.
2. Export credentials. Nothing is stored in files:
   ```bash
   export LAB_USER=automation-ro
   read -rs LAB_PASS && export LAB_PASS
   ```
3. Accept host keys once (`ssh pe1` etc.); `host_key_checking` is on.
4. Test: `cd ansible && ansible -i inventory/local.yml all -m ansible.netcommon.cli_command -a "command='show version'"`

## Layout

```
ansible/
  ansible.cfg            defaults (inventory, filter plugins, timeouts)
  inventory/             lab.yml (devices), offline.yml (fixtures), group_vars per platform
  playbooks/             backup, pre_post_check, compliance, restore, nso_provision, change
  playbooks/tasks/       collect.yml: live CLI or recorded output, same code path
  playbooks/templates/   Markdown report templates
  filter_plugins/        netcheck.py: parsers, pre/post diff, compliance engine
  vars/                  compliance_rules.yml, services/<change>.yml
  fixtures/              recorded show output and configs for offline runs and tests
```

## Adding a platform command

Health commands live in `inventory/group_vars/<platform>.yml` under `health_commands`.
The keys `bgp`, `interfaces` and `isis` are parsed; any other key is collected and
saved raw. To parse a new command, add a parser in `filter_plugins/netcheck.py`, a
recorded sample in `fixtures/`, and a test in `tests/test_netcheck.py`.
