-- Access OS WM edition (Hyprland) -- unified clipboard keys.
--
-- SUPER + A/C/X/V mean select-all / copy / cut / paste in EVERY
-- window, including terminals -- the Omarchy behaviour the MiracleWM
-- config could not ship (MiracleWM has no key-injection action;
-- Stage A finding, Dec 2026).
--
-- Mechanism, copied from Omarchy's own implementation: Hyprland's
-- send_key_state dispatcher injects a synthetic chord into the
-- focused surface WITHOUT triggering compositor binds. A plain
-- virtual-keyboard injection (wtype) does not work here: the
-- physically held SUPER would merge into the injected chord.
-- Omarchy sends the chord as a down/up pair split by a short timer,
-- which also works around send events occasionally leaving synthetic
-- key state stuck (hyprwm/Hyprland discussion #14099).
--
-- Terminals use CTRL+SHIFT+<key> for copy/paste; other windows use
-- CTRL+<key>. The terminal set below is matched on window class.
--
-- SCAFFOLD STATUS: the send_key_state down/up pattern and the timer
-- are Omarchy's, verified from their tree. The active-window class
-- lookup (hl.get_active_window) must be confirmed against the
-- 0.57 Lua stubs (/usr/share/hypr/stubs/hl.meta.lua in the hyprland
-- package) when this config is first run under 0.57.2 -- see
-- wm-hyprland/README.md, "Open verification items".

local terminals = {
    ["foot"] = true,
    ["org.gnome.Ptyxis"] = true,
    ["kgx"] = true,
    ["kitty"] = true,
    ["Alacritty"] = true,
}

local function send_chord(mods, key)
    hl.dispatch(hl.dsp.send_key_state({ mods = mods, key = key, state = "down" }))
    hl.timer(function()
        hl.dispatch(hl.dsp.send_key_state({ mods = mods, key = key, state = "up" }))
    end, { timeout = 50, type = "once" })
end

local function universal(key)
    return function()
        local win = hl.get_active_window()
        local class = win and win.class or ""
        if terminals[class] then
            send_chord("CTRL + SHIFT", key)
        else
            send_chord("CTRL", key)
        end
    end
end

hl.bind("SUPER + A", universal("A"), { description = "Select all" })
hl.bind("SUPER + C", universal("C"), { description = "Copy" })
hl.bind("SUPER + X", universal("X"), { description = "Cut" })
hl.bind("SUPER + V", universal("V"), { description = "Paste" })

-- Clipboard history stays on the panels plane (SUPER+CTRL+V opens
-- the wayclip panel; see bindings.lua) -- SUPER+V itself is paste.
