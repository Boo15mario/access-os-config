# Hyprland tree migrations

Update migrations for the Hyprland config tree follow the MiracleWM
tree's authoring contract (see the migrations README in the wm/
tree of access-os-config): numbered shell scripts, idempotent,
recorded in a per-user done-file, user-modified configs left
untouched and logged.

The runner is shared in intent with `access-os-wm-migrate`; the
Hyprland tree's state lives under
`~/.local/state/access-os/wm-hyprland/`. Generalising the runner to
take a tree argument (or shipping a thin hyprland variant) is part
of landing this tree in access-os-config — see
wm-hyprland/README.md, "Open verification items". No migrations
exist yet; the first one will be needed the first time a shipped
default changes for existing installs.
