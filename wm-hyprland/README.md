# wm-hyprland — Access OS WM edition config for Hyprland

Status: SCAFFOLD (Dec 26, 2026). Alek switched the WM edition's
compositor from MiracleWM to **Hyprland on both tracks** (Fedora
first, then Tumbleweed). This tree is the shared Hyprland config for
both tracks. The MiracleWM tree (`wm/` in access-os-config) is NOT
touched by the switch and stays in the repo as the previous
edition's config.

Target compositor: **Hyprland 0.57.2**, packaged by Boo15mario
(Fedora: access-copr → boo15mario/access-os COPR; Tumbleweed:
access-os-obs → home:Boo15mario:AccessOS). Hyprland 0.57 reads ONLY
Lua config (`~/.config/hypr/hyprland.lua`); the old hyprlang
`hyprland.conf` is gone upstream, so there is no .conf variant of
this tree and none should be created.

## Layout (mirrors the wm/ tree's conventions)

- `usr/share/access-os/wm-hyprland/defaults/hypr/` — canonical
  shipped defaults: `hyprland.lua` (requires the `accessos/`
  modules in order), `hypridle.conf`, and `accessos/{monitors,
  input,looknfeel,clipboard,autostart,bindings}.lua`.
- `etc/skel/.config/hypr/` — the same files as the skel seed for
  new accounts (kept byte-identical to the canonical defaults,
  same pattern as the MiracleWM tree).
- `usr/share/access-os/wm-hyprland/hotkeys.txt` — single data
  source for the Super+K GTK hotkey reference and
  `access-os hotkeys`, as in the MiracleWM tree.
- `usr/share/access-os/wm-hyprland/migrations/` — update
  migrations (contract in its README).
- `usr/bin/access-os-hyprland-session` — session launcher used by
  the greetd session entry.
- `usr/share/wayland-sessions/accessos-hyprland.desktop` — the
  session entry waygreet lists. greetd itself is unchanged: the
  greeter offers this session next to the MiracleWM one while both
  are installed.
- `usr/libexec/access-os-hyprland-seed` — first-login seeding
  (copy-if-missing) of the defaults into ~/.config/hypr.

## How the MiracleWM work maps over

- **Keybinding planes** — unchanged constitution (Super system,
  Super+Shift apps, Super+Ctrl panels/session, Super+Ctrl+Alt
  notices/toggles), expressed with `hl.bind`. Window/workspace
  dispatchers differ (hl.dsp.*), and two things Hyprland makes
  possible are NEW: unified clipboard keys and full-output zoom.
- **Unified clipboard keys** (Super+A/C/X/V) — impossible on
  MiracleWM (no key injection; Stage A). On Hyprland they use
  Omarchy's own mechanism: `send_key_state` down/up injection into
  the focused surface (accessos/clipboard.lua).
- **Zoom** — Hyprland's built-in `cursor:zoom_factor` (full-output,
  pointer-following), bound Omarchy-style on Super+Ctrl+Z /
  Super+Ctrl+Alt+Z. Replaces the MiracleWM cursor-lens magnifier
  (which used Super+Esc / Super+= / Super+-). KEYMAP DIVERGENCE —
  see "Decisions for Alek".
- **Idle/lock** — hypridle (ext-idle-notify-v1, which Mir lacks)
  drives timeouts; lock still goes through `access-os lock` →
  waylock (ext-session-lock works on Hyprland). Defaults in
  hypridle.conf include a spoken pre-lock warning.
- **access-os CLI, toggles, notices** — unchanged. Toggle state is
  still flag files; the Lua binds call the same CLI verbs as the
  MiracleWM custom actions did. Do-not-disturb is still flag-only
  until waynotify consumes it; night-light still records state
  only on this stack (no gamma protocol promise made either way).
- **Config discipline** — defaults vs overrides, .bak restores and
  update migrations carry over; the seed script here is the
  Hyprland tree's bootstrap (the shared migration runner was
  generalised to take a tree argument in Release 9, and the
  seed runs it for this tree at session start).

## Per-track wiring (what differs)

- **Fedora**: ships in the access-os-config-wm spec as an
  additional tree (spec Release bump when landed); the WM image's
  package list swaps miracle-wm for the hyprland stack from
  boo15mario/access-os COPR. greetd/waygreet packages unchanged.
- **Tumbleweed**: ships in the OBS access-os-config-wm package the
  same way; the image swaps miracle-wm (OBS) for the hyprland
  stack from home:Boo15mario:AccessOS. Tumbleweed's components run
  as systemd user units (Sarah's rev-8 pattern) — the autostart
  module's exec_cmd list is the Fedora path; the Tumbleweed image
  keeps its unit-based start and the config's autostart entries
  must not double-start them. Reconcile at image-wiring time.
- Both: the waygreet session list comes from
  /usr/share/wayland-sessions, so no greeter config change is
  needed to offer the Hyprland session.

## Plugin system impact (Stage D design)

The Stage D design (plugin-system-design.md) copies Omarchy's
plugin mechanics for our GTK host family. Under Hyprland:
- **D2 (entry points are Python, not QML) is unchanged** — our
  shell stays GTK; Hyprland being Omarchy's compositor does not
  make Quickshell any more accessible (the AT-SPI hole is in the
  shell toolkit, not the compositor).
- **D1 (family of GTK hosts) is unchanged.**
- What gets CLOSER to Omarchy: the compositor layer itself —
  config language (Lua), session launch via greetd, hypridle,
  and the plugin *distribution* story can now include Hyprland's
  own plugin mechanism (hyprpm) as a neighbouring system for
  compositor plugins. That is a compositor-plugin channel, NOT a
  replacement for the Stage D shell-plugin design; the two must
  not be conflated (different trust and accessibility stories).
- D3 (GTK/AT-SPI plugin UI contract) and D4 (paths/prefix/CLI)
  are unchanged.

## Decisions for Alek (flagged, not made)

1. **Super+A changes meaning.** MiracleWM config: Super+A =
   launcher. Omarchy/Hyprland: Super+A = select-all, launcher on
   Super+Space. This scaffold follows Omarchy (that is the
   switch's premise). Alternative: keep Super+A as launcher and
   move unified clipboard to Super+Shift+C/X/V + Super+Ctrl+V —
   works, but breaks the "copy Omarchy" rule and the terminal
   paste key becomes the panel key's neighbour. Alek's call.
2. **Zoom keys diverge** from the MiracleWM magnifier keys
   (Super+Ctrl+Z vs Super+Esc/=/-). Scaffold follows Omarchy.
3. **Terminal default** in bindings.lua is `foot` (Omarchy's
   default) — must be reconciled with the terminal the WM images
   actually ship when this tree lands.

## Open verification items (before this config is claimed working)

- Run under real Hyprland 0.57.2: `Hyprland --verify-config`
  clean, `hyprctl configerrors` empty. Several Lua API shapes
  (hl.dsp.window.fullscreen(), window.move({direction=}),
  hl.get_active_window().class, hl.timer options, bind option
  `mouse = true`) follow the 0.56/0.57 community-documented API
  and MUST be checked against the stubs the package ships
  (/usr/share/hypr/stubs/hl.meta.lua).
- Guest proof: greetd → waygreet → accessos-hyprland session →
  components up → Orca speaking → lock/unlock via hypridle
  timeout and Super+Ctrl+L. Not yet run (this pass is scaffold +
  packaging, no image builds).
- Migration runner generalisation — DONE in Release 9: the
  shared runner takes the tree as an argument (no argument
  keeps the MiracleWM behaviour); the first Hyprland migration
  (2026122701) ships with it.
- wayclip under Hyprland: it was ported to ext-data-control for
  Mir; Hyprland also exposes ext-data-control (and wlr-data-
  control) — re-verify the daemon binds and history works.
