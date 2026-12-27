# Access OS WM edition -- session configuration system

This directory (`/usr/share/access-os/wm/`) is the WM edition's
configuration home, installed by the access-os-config-wm package
from Boo15mario/access-os-config. It holds the pieces that make the
session configuration survivable across updates, a design adapted
from Omarchy's config discipline (defaults vs overrides, backups,
migrations, everything-is-a-command).

## The layers

* **Shipped defaults** -- `defaults/miracle-wm/config.yaml` is the
  package-owned MiracleWM configuration. Updates overwrite it;
  never edit the installed copy.
* **User overrides** -- your copy is
  `~/.config/miracle-wm/config.yaml`, seeded from
  `/etc/skel/.config/miracle-wm/config.yaml` when your account was
  created. It is yours: package updates never overwrite it.
* **Restore** -- `access-os config restore` copies the shipped
  Hyprland default over your copy under `~/.config/hypr/`,
  keeping each replaced file as `<name>.bak.<timestamp>`
  (retargeted from the MiracleWM config in Release 8).
* **Migrations** -- `migrations/` holds small scripts that carry
  existing users' configuration forward when a release changes the
  defaults (see `migrations/README.md`). They run at session start
  via `access-os-wm-migrate`, only ever replace files that are
  still byte-identical to the default they supersede, and always
  keep a `.bak.<timestamp>` copy. Since Release 9 the one runner
  serves both trees: it takes the tree (`miraclewm` or
  `hyprland`) as an argument, and the Hyprland tree's migrations
  live in `/usr/share/access-os/wm-hyprland/migrations/` with
  their own state directory.

## The access-os command

Hotkeys, menus and the terminal all call the same `access-os`
commands, so the three can never drift apart:

* `access-os hotkeys` -- the hotkey reference as a GTK list a
  screen reader can read (`--text` for plain text; the data is
  the running session tree's `hotkeys.txt` -- this directory's
  under MiracleWM, the Hyprland tree's under Hyprland).
* `access-os lock` -- lock the session (waylock).
* `access-os toggle <do-not-disturb|stay-awake|night-light>` --
  mode toggles. State is a flag file in
  `~/.local/state/access-os/toggles/`; `access-os toggle enabled
  <name>` answers by exit code for scripts.
* `access-os notice <time|date|battery>` -- a status readout,
  printed and spoken.
* `access-os config restore|migrate` -- the restore and migration
  entry points above.

## Keybinding planes

The MiracleWM keybinds are organised in planes, adapted from
Omarchy: Super is the system, Super+Shift is applications,
Super+Ctrl is panels and session actions, Super+Ctrl+Alt is
notices and toggles. The full table is `hotkeys.txt`. Rules for
adding keys: pick the plane by what the key does; never move an
existing key to make room; adding Alt makes a variant of the same
thing, never an unrelated action.

## Capability notes (checked 2026-12-26, MiracleWM 0.13 / Mir)

* The magnifier is a built-in MiracleWM feature (lens around the
  pointer, Super+Esc) and is configured, off by default, in the
  shipped config.
* Screen capture is available both ways tools expect
  (zwlr_screencopy_manager_v1 and ext_image_copy_capture_manager_v1
  are both advertised).
* There is no idle-notification protocol (no
  ext_idle_notifier_v1), so idle-triggered locking is not wired;
  stay-awake works through a logind idle inhibition.
* Mir exposes no gamma-control protocol, so the night-light
  toggle records state but cannot shift colours yet.
* Unified clipboard keys (Super+C / Super+V everywhere) are not
  bound: MiracleWM binds keys to commands only and has no
  key-translation action. Mir does advertise the virtual-keyboard
  protocol, so a helper may make this possible later; it is not
  promised until it is proven working.
* The greeter (waygreet) takes its appearance from
  /etc/greetd/waygreet.toml, which supports a GTK theme name, a
  custom CSS file, high contrast and font scaling -- the palette
  work planned next reaches the greeter through the CSS file.
