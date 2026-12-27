-- Access OS WM edition (Hyprland) -- input defaults.
--
-- Keyboard layout reset at lock (waylock's stolen-from-Omarchy
-- detail) lives in the locker, not here; this file only sets the
-- session's base input behaviour.

hl.config({
    input = {
        kb_layout = "us",
        follow_mouse = 1,
        touchpad = {
            natural_scroll = false,
            tap_to_click = true,
        },
    },
})
