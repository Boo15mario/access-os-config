# Access OS WM config migrations

This directory holds the update migrations for the Access OS WM
edition's session configuration. The pattern is Omarchy's: when a
release changes the shipped configuration, a migration carries
existing users forward instead of the change only reaching fresh
installs.

## How it runs

`access-os-wm-migrate` runs once per session start (a
`startup_apps` one-shot in the shipped MiracleWM configuration) and
by hand with `access-os config migrate`. It runs every migration
here that the user has not already completed, in filename order,
and records completions in
`~/.local/state/access-os/wm/migrations.done`. Activity is logged
to `~/.local/state/access-os/wm/migrate.log`.

## Writing a migration

* Name it `YYYYMMDDNN-<slug>.sh`: the date it was written and a
  two-digit sequence for the day. Names sort in run order.
* Make it executable, `#!/bin/bash`, and safe to run any number of
  times (idempotent): the runner only records success, and a
  migration that fails stays pending and runs again next session.
* Exit 0 when the migration's work is done OR when there is
  legitimately nothing to do (for example the user's file is
  user-modified and must be left alone). Exit non-zero only for a
  real failure that should be retried.
* Never destroy a user-modified file. The established pattern for
  replacing a configuration file is: replace it only when it is
  byte-identical (by sha256) to the shipped default the migration
  supersedes, and keep the replaced file as
  `<file>.bak.<timestamp>` first. Anything else is left in place
  and logged.
* Write progress lines to stdout; the runner appends them to the
  migration log.
* Keep migrations small and single-purpose. If a change needs a
  new shipped default, the new default lands in
  `/usr/share/access-os/wm/defaults/` in the same release, and the
  migration points users at it.
