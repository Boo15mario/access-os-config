# Access OS WM edition configuration

This `wm/` tree is the configuration overlay for the Access OS **WM
edition** (MiracleWM + greetd/waygreet + the GTK shell components). It
sits beside the repository's existing root overlay (the Arch/Niri-era
tree in `etc/` and `usr/` at the repository root), which it does not
modify.

## Layout

Like the existing tree, paths under `wm/` mirror the installed
system's paths: applying the overlay means copying `wm/etc/...` to
`/etc/...` and `wm/usr/...` to `/usr/...`. Keeping each edition in its
own overlay root lets the editions evolve independently — the Niri
tree's greetd configuration and the WM tree's greetd configuration
describe different default sessions and must not overwrite each other.

## Contents

- `etc/greetd/config.toml` — greetd runs waygreet (inside cage, under
  dbus-run-session so Orca gets a working AT-SPI bus at the greeter),
  via the `usr/libexec/access-os-greeter-session` wrapper, which
  plays the boot sound in the background and then execs waygreet.
- `etc/greetd/waygreet.toml` — waygreet starts Orca and PipeWire audio
  automatically at the login screen.
- `etc/skel/.config/miracle-wm/config.yaml` — the default MiracleWM
  session configuration for new users: the Access OS GTK shell
  (wayshell panel and launcher) instead of the stock
  QuickShell/DankMaterialShell shell, the session daemons (waytray,
  waynotify, waysounds), Orca autostart, and the accessible keybinds
  (Super+A launcher; volume/brightness keys announce through wayosd).
- `usr/share/applications/mimeapps.list` — the WM session's
  system default applications: folders open in Caja (MATE's
  file manager, the edition's file manager) via
  caja-folder-handler.
- `usr/share/glib-2.0/schemas/60-access-os-caja.gschema.override`
  — Caja never draws desktop icons in the WM session
  (show-desktop-icons off; every Caja desktop icon hidden).
  Caja is the file manager, never the desktop handler.
- `usr/share/sounds/access-os/` — the session sounds: `system-boot.oga`
  (boot, at the greeter), `login.wav` (session start; Alek's own
  sound from this repository's `etc/access-os/sounds/`), and
  `system-shutdown.oga` (shutdown and log off). See the README in
  that directory for provenance and how to replace them.
- `usr/libexec/access-os-sound-play` — the sound player helper used
  by every sound hook (greeter wrapper, session startup, log off,
  shutdown service). It never fails its caller.
- `usr/libexec/access-os-greeter-session` — the greetd greeter
  wrapper described above.
- `usr/libexec/access-os-logoff` — the Super+Shift+E log-off action:
  plays the shutdown sound, then ends the session.
- `usr/lib/systemd/system/access-os-shutdown-sound.service` — a
  oneshot service whose stop, at the start of the shutdown sequence,
  plays the shutdown sound (bounded by an 8-second stop timeout).

The Access OS WM image (Boo15mario/access-os, `boo15mario-fedora-wm/`)
seeds these same files from its `config.sh` while the component
packages are still being packaged; this repository remains the source
of truth for their contents. Once an `access-os-config-wm` package
exists in the boo15mario/access-os COPR, the image will install the
files from the package instead.

## The access-os command and the configuration system

Everything the hotkeys do is also an `access-os` command, and the
hotkeys call the command, so the key, the menu and the terminal can
never drift apart:

* `access-os hotkeys` -- the hotkey reference as a GTK list Orca
  can read (Super+K); `--text` prints the same data
  (`wm/usr/share/access-os/wm/hotkeys.txt`).
* `access-os lock` -- waylock.
* `access-os toggle <do-not-disturb|stay-awake|night-light>` --
  mode toggles with flag-file state under
  `~/.local/state/access-os/toggles/`; `toggle enabled <name>`
  answers by exit code for scripts.
* `access-os notice <time|date|battery>` -- spoken status readouts.
* `access-os config restore|migrate` -- restore the shipped
  MiracleWM default (keeping a `.bak.<timestamp>` copy) and run
  pending config migrations.

Keybinds are organised in planes: Super is the system,
Super+Shift applications, Super+Ctrl panels and session actions,
Super+Ctrl+Alt notices and toggles. Existing keys are never moved
or shadowed to make room (Super+Shift+P stays MiracleWM's
pin-to-workspace toggle, so the process viewer is on
Super+Shift+M).

Configuration discipline, adapted from Omarchy: the package-owned
default lives at
`wm/usr/share/access-os/wm/defaults/miracle-wm/config.yaml`
(installed under `/usr/share/access-os/wm/`, never user-edited);
`/etc/skel` seeds the user's own copy; updates reach existing
users through migrations in
`wm/usr/share/access-os/wm/migrations/`, run at session start by
`access-os-wm-migrate`. A migration only ever replaces a file that
is still byte-identical to the default it supersedes, and keeps a
timestamped backup. The full discipline is documented in
`wm/usr/share/access-os/wm/README.md`.

Capability notes from the 2026-12-26 checks (live guest evidence,
MiracleWM 0.13 / Mir 2.32): the magnifier is a built-in MiracleWM
feature and is configured, off by default, in the shipped config;
both screencopy protocols are advertised; there is no
idle-notification protocol, so idle-triggered locking is not
wired; Mir exposes no gamma control, so the night-light toggle
records state without applying a colour shift yet; unified
clipboard keys are not bound (MiracleWM binds keys to commands
only -- the virtual-keyboard protocol Mir advertises is the
possible future route, unproven).
