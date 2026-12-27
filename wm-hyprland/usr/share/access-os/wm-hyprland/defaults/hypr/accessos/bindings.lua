-- Access OS WM edition (Hyprland) -- keybinding planes.
--
-- The planes are the edition's keymap constitution, copied from
-- Omarchy and identical in spirit to the MiracleWM config's planes:
--   SUPER             -> system (windows, workspaces, core surfaces)
--   SUPER + SHIFT     -> apps
--   SUPER + CTRL      -> panels and session
--   SUPER + CTRL+ALT  -> notices and toggles (spoken, via access-os)
-- Adding a key: pick the plane by what the key DOES. Alt always makes
-- a variant of the same thing, never something unrelated. Never move
-- an existing key to make room.
--
-- Every spoken/panel action goes through the same `access-os` CLI
-- the MiracleWM config uses, so hotkeys, menus and the terminal all
-- flip the same switches. The human-readable list of these binds is
-- ../hotkeys.txt (single data source for `access-os hotkeys` and the
-- Super+K GTK reference window).

local terminal = "foot" -- MUST match the terminal the image ships;
                        -- verify against the MiracleWM config when
                        -- this tree lands in access-os-config.

-- ---------------------------------------------------------------
-- SUPER plane: system
-- ---------------------------------------------------------------
hl.bind("SUPER + RETURN", hl.dsp.exec_cmd(terminal),
    { description = "Terminal" })
-- Launcher is SUPER+SPACE (Omarchy's menu key). SUPER+A belongs to
-- the unified clipboard keys (select-all) -- see clipboard.lua.
-- DIVERGENCE from the MiracleWM config, where SUPER+A was the
-- launcher: flagged for Alek in wm-hyprland/README.md.
hl.bind("SUPER + SPACE", hl.dsp.exec_cmd("wayshell-launcher"),
    { description = "Application launcher" })
hl.bind("SUPER + K", hl.dsp.exec_cmd("access-os-hotkeys"),
    { description = "Hotkey reference (spoken list)" })
hl.bind("SUPER + Q", hl.dsp.window.close(),
    { description = "Close window" })
hl.bind("SUPER + F", hl.dsp.window.fullscreen(),
    { description = "Toggle fullscreen" })
hl.bind("SUPER + ALT + F", hl.dsp.window.float({ action = "toggle" }),
    { description = "Toggle floating" })

-- Focus: arrows and hjkl
for key, dir in pairs({ LEFT = "l", RIGHT = "r", UP = "u", DOWN = "d",
                        H = "l", L = "r", K = "u", J = "d" }) do
    -- NOTE: SUPER+K is the hotkey reference above; the hjkl focus
    -- set therefore uses H/J/L and arrow keys, with K left to the
    -- reference. (MiracleWM config has the same collision and the
    -- same resolution.)
    if key ~= "K" then
        hl.bind("SUPER + " .. key, hl.dsp.focus({ direction = dir }),
            { description = "Focus " .. dir })
    end
end

-- Move window with focus keys' shifted-system variant:
-- SUPER + ALT + arrows/hjkl moves the window (Alt = variant rule).
for key, dir in pairs({ LEFT = "l", RIGHT = "r", UP = "u", DOWN = "d",
                        H = "l", L = "r", J = "d" }) do
    hl.bind("SUPER + ALT + " .. key, hl.dsp.window.move({ direction = dir }),
        { description = "Move window " .. dir })
end

-- Workspaces 1..10 on SUPER + 1..0, move-to on SUPER + ALT + 1..0
-- (Alt = variant of the workspace keys, per the planes rules).
for i = 1, 10 do
    local key = tostring(i % 10)
    hl.bind("SUPER + " .. key, hl.dsp.focus({ workspace = i }),
        { description = "Workspace " .. i })
    hl.bind("SUPER + ALT + " .. key, hl.dsp.window.move({ workspace = i }),
        { description = "Move window to workspace " .. i })
end

-- Mouse: drag to move, right-drag to resize (bindm equivalents).
hl.bind("SUPER + mouse:272", hl.dsp.window.drag(), { mouse = true })
hl.bind("SUPER + mouse:273", hl.dsp.window.resize(), { mouse = true })

-- ---------------------------------------------------------------
-- SUPER + SHIFT plane: apps
-- ---------------------------------------------------------------
hl.bind("SUPER + SHIFT + B", hl.dsp.exec_cmd("firefox"),
    { description = "Web browser" })
hl.bind("SUPER + SHIFT + F", hl.dsp.exec_cmd("caja"),
    { description = "File manager (Caja)" })
hl.bind("SUPER + SHIFT + M", hl.dsp.exec_cmd("procwatch"),
    { description = "Process viewer" })
-- Logoff keeps the MiracleWM edition's key (Super+Shift+E) and its
-- shutdown/logoff sound path.
hl.bind("SUPER + SHIFT + E", hl.dsp.exec_cmd("access-os-logoff"),
    { description = "Log off" })
-- Grandfathered lock key from the MiracleWM config; the canonical
-- lock bind is SUPER+CTRL+L (panels/session plane) below.
hl.bind("SUPER + SHIFT + L", hl.dsp.exec_cmd("access-os lock"),
    { description = "Lock screen" })

-- ---------------------------------------------------------------
-- SUPER + CTRL plane: panels and session
-- ---------------------------------------------------------------
hl.bind("SUPER + CTRL + L", hl.dsp.exec_cmd("access-os lock"),
    { description = "Lock screen" })
hl.bind("SUPER + CTRL + N", hl.dsp.exec_cmd("waynotify-panel"),
    { description = "Notifications panel" })
hl.bind("SUPER + CTRL + V", hl.dsp.exec_cmd("wayclip-panel"),
    { description = "Clipboard history panel" })
hl.bind("SUPER + CTRL + A", hl.dsp.exec_cmd("wayvol"),
    { description = "Audio mixer panel" })

-- ---------------------------------------------------------------
-- SUPER + CTRL + ALT plane: notices and toggles (spoken)
-- ---------------------------------------------------------------
hl.bind("SUPER + CTRL + ALT + T", hl.dsp.exec_cmd("access-os notice time"),
    { description = "Speak the time" })
hl.bind("SUPER + CTRL + ALT + D", hl.dsp.exec_cmd("access-os notice date"),
    { description = "Speak the date" })
hl.bind("SUPER + CTRL + ALT + B", hl.dsp.exec_cmd("access-os notice battery"),
    { description = "Speak battery level" })
hl.bind("SUPER + CTRL + ALT + S", hl.dsp.exec_cmd("access-os toggle do-not-disturb"),
    { description = "Toggle do-not-disturb (silence)" })
hl.bind("SUPER + CTRL + ALT + W", hl.dsp.exec_cmd("access-os toggle stay-awake"),
    { description = "Toggle stay-awake" })
hl.bind("SUPER + CTRL + ALT + N", hl.dsp.exec_cmd("access-os toggle night-light"),
    { description = "Toggle night light" })

-- ---------------------------------------------------------------
-- Media keys (work on the lock screen too: locked = true).
-- wayosd observes PipeWire state and announces changes with speech,
-- as it does under MiracleWM.
-- ---------------------------------------------------------------
hl.bind("XF86AudioRaiseVolume",
    hl.dsp.exec_cmd("wpctl set-volume @DEFAULT_AUDIO_SINK@ 5%+"),
    { locked = true, repeating = true, description = "Volume up" })
hl.bind("XF86AudioLowerVolume",
    hl.dsp.exec_cmd("wpctl set-volume @DEFAULT_AUDIO_SINK@ 5%-"),
    { locked = true, repeating = true, description = "Volume down" })
hl.bind("XF86AudioMute",
    hl.dsp.exec_cmd("wpctl set-mute @DEFAULT_AUDIO_SINK@ toggle"),
    { locked = true, description = "Mute toggle" })
hl.bind("XF86MonBrightnessUp",
    hl.dsp.exec_cmd("brightnessctl set 5%+"),
    { locked = true, repeating = true, description = "Brightness up" })
hl.bind("XF86MonBrightnessDown",
    hl.dsp.exec_cmd("brightnessctl set 5%-"),
    { locked = true, repeating = true, description = "Brightness down" })
