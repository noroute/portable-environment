# Vendored from agentic-mac

`bin/` comes from [lab129-ai/agentic-mac](https://github.com/lab129-ai/agentic-mac), commit
`7ed6abf4af036db806d595601f61f57dcaf33279` (MIT, see LICENSE): `modules/agents/bin` and
`modules/cockpit/bin`. `raycast/open-project.sh` and `raycast/kill-port.sh` come from
`modules/launcher/scripts`.

The first commit of this folder holds the unchanged copies. Changes since then:

- `show-terminal` (new): brings Ghostty to the front when AeroSpace is not installed. `next-agent`,
  `cr` and `show-herdr` use it.
- `open-project`: looks in `$AGENTIC_PROJECTS`, default `~/git`, instead of a `projects` file; only
  direct subfolders, so `kindle` finds `kindle-dashboard` and not `kindle-dashboard/kindle`; reuses
  a herdr workspace that has a pane in the folder, whatever its label.

Not taken: `setup.sh` (rcm does that job), Karabiner, the AeroSpace config, `show-window` and the
`herdr-at-work` skill.

To update: copy the files again, reapply the changes above, and run upstream's `tests/test_cr.py`,
`test_herdr.py` and `test_cockpit.py` against them.
