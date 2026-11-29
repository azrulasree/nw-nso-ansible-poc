# Results

## Headline

**Manual pre/post-change checks: from ~60 min to ~20 min per device.**

## Where the time went

Before, an engineer did this by hand for every device in a change:

| Step | Manual | Automated |
|---|---|---|
| Log in, run the check commands (BGP, interfaces, IGP, ...) | Typed per device, per phase | `pre_post_check.yml -e phase=pre` runs them in parallel on every device |
| Save output for the change record | Copy-paste into a text file | Saved per device, raw and parsed (`<device>-pre.txt`, `.json`) |
| Back up the config | Separate step, often skipped | `backup.yml`, checksummed, with drift flag |
| After the change, run everything again | Typed again | `-e phase=post` |
| Compare before and after | Read two screens side by side, line by line | Parsed diff: BGP state per neighbour, prefix counts, interface state, IS-IS adjacencies |
| Decide pass or fail, write it up | Judgement plus a hand-written note | PASS / WARN / FAIL per device, Markdown report ready to attach |

The remaining time per device is the engineer reviewing the report and the change
itself, which is where their attention should go.

## Other outcomes

| Outcome | Detail |
|---|---|
| Regressions caught by the tool, not by eye | Example: [post-change report](examples/post-change-report-CHG-LAB-0042.md) flags a link and BGP session that dropped during the window |
| Compliance audit across three platforms in one run | Example: [compliance report](examples/compliance-report.md) |
| Rollback in one command for NSO-managed services | [walkthrough 1](../nso/examples/01-bgp-peer-dry-run-commit-rollback.md) |
| Feasibility recommendation to stakeholders | [recommendation.md](recommendation.md) |
| Handover to the ops team | [knowledge base](kb/README.md) |
