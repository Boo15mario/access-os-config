-- Access OS WM edition (Hyprland) -- monitors.
-- Catch-all: every output at its preferred mode, auto position,
-- scale 1. Users with fixed multi-monitor layouts override this in
-- their own ~/.config/hypr/accessos/monitors.lua.

hl.monitor({
    output = "",
    mode = "preferred",
    position = "auto",
    scale = "auto",
})
