# Hyprland tree migrations

Update migrations for the Hyprland config tree follow the MiracleWM
tree's authoring contract (see the migrations README in the wm/
tree of access-os-config): numbered shell scripts, idempotent,
recorded in a per-user done-file, user-modified configs left
untouched and logged.

The runner is the shared `access-os-wm-migrate`, generalised in
Release 9 to take the tree as an argument:
`access-os-wm-migrate hyprland` runs this directory with state
under `~/.local/state/access-os/wm-hyprland/`. The Hyprland seed
helper invokes it at session start, and `access-os config
migrate` reaches it too. The first migration, 2026122701, seeds
any missing config files and fixes the dead wayclip-panel /
waynotify-panel bindings shipped in Releases 7-8.
