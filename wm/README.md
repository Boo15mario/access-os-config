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
  dbus-run-session so Orca gets a working AT-SPI bus at the greeter).
- `etc/greetd/waygreet.toml` — waygreet starts Orca and PipeWire audio
  automatically at the login screen.
- `etc/skel/.config/miracle-wm/config.yaml` — the default MiracleWM
  session configuration for new users: the Access OS GTK shell
  (wayshell panel and launcher) instead of the stock
  QuickShell/DankMaterialShell shell, the session daemons (waytray,
  waynotify, waysounds), Orca autostart, and the accessible keybinds
  (Super+A launcher; volume/brightness keys announce through wayosd).

The Access OS WM image (Boo15mario/access-os, `boo15mario-fedora-wm/`)
seeds these same files from its `config.sh` while the component
packages are still being packaged; this repository remains the source
of truth for their contents. Once an `access-os-config-wm` package
exists in the boo15mario/access-os COPR, the image will install the
files from the package instead.
