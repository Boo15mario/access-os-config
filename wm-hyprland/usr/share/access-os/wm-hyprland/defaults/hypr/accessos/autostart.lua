-- Access OS WM edition (Hyprland) -- session autostart.
--
-- The MiracleWM config starts the same components from its
-- startup_apps list; here they hang off the hyprland.start event.
-- Order matters: seed first (it installs the user's config copy on
-- first login), the AT-SPI bus bridge before Orca, then the shell
-- components. The login sound is the access-os-sound-play
-- one-shot the MiracleWM startup list also carries. waysounds
-- is NOT started here: it speaks only MiracleWM's i3-IPC socket
-- and cannot run under Hyprland (window/workspace event sounds
-- on Hyprland remain unimplemented); it stays in the MiracleWM
-- tree's startup list, where it works.

hl.on("hyprland.start", function()
    -- First-login seeding of ~/.config/hypr from the shipped
    -- defaults (never overwrites existing files) + pending config
    -- migrations. Mirrors the MiracleWM tree's migration-runner
    -- startup entry; see ../migrations/README.md.
    hl.exec_cmd("/usr/libexec/access-os-hyprland-seed")

    -- Release 13: packaged announcer, serialized and checked through plugin IPC.
    -- No keyword configuration: this session uses the Lua config stack.
    hl.exec_cmd("/usr/libexec/access-os-hypr-access-load")

    -- Accessibility: Orca. The AT-SPI bus itself is a systemd user
    -- unit in the WM images (same as under MiracleWM), not started
    -- from here.
    hl.exec_cmd("orca")

    -- Shell components (the way* family + the panel). The two
    -- daemon/client pairs start daemon first: waytray's client
    -- calls org.waytray.Daemon on the session bus and wayclip's
    -- client talks to its daemon's IPC socket, and neither
    -- daemon is activatable (their packages ship no D-Bus
    -- service or systemd unit files), so a client started alone
    -- fails. The MiracleWM config's startup_apps carry the
    -- daemons the same way.
    hl.exec_cmd("wayshell-panel")
    hl.exec_cmd("waytray-daemon")
    -- The tray client runs under access-os-waytray-supervise,
    -- not bare: it exits when the session locks (its layer
    -- surface does not survive the lock transition) and nothing
    -- else in this stack relaunches it on unlock, so the
    -- supervisor relaunches it, waiting out any active lock.
    -- (Release 12; migration 2026122903 repairs existing
    -- installs. The wayclip client needs no supervisor: it
    -- survives the lock transition.)
    hl.exec_cmd("/usr/libexec/access-os-waytray-supervise")
    hl.exec_cmd("waynotify")
    hl.exec_cmd("wayclip-daemon")
    hl.exec_cmd("wayclip")

    -- Login sound, once the session is up (the MiracleWM
    -- config's startup_apps carry the same one-shot).
    hl.exec_cmd("/usr/libexec/access-os-sound-play --wait-for-audio 15 login")

    -- Idle: hypridle drives the timeouts in
    -- ~/.config/hypr/hypridle.conf (lock via access-os lock ->
    -- waylock; dpms off/on). Hyprland implements
    -- ext-idle-notify-v1, which MiracleWM/Mir does not -- this is
    -- the Stage A idle gap, closed by the compositor switch.
    hl.exec_cmd("hypridle")
end)
