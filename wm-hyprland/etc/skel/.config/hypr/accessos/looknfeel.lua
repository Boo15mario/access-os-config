-- Access OS WM edition (Hyprland) -- look, layout and zoom.
--
-- Access OS defaults are deliberately plain: no blur, no shadows,
-- animations off (they spend GPU and give this edition's users
-- nothing back). The one visual feature that IS accessibility is
-- the compositor zoom, bound at the bottom.

hl.config({
    general = {
        gaps_in = 4,
        gaps_out = 8,
        border_size = 2,
        layout = "dwindle",
        resize_on_border = false,
    },
    dwindle = {
        preserve_split = true,
    },
    decoration = {
        rounding = 0,
        blur = { enabled = false },
        shadow = { enabled = false },
    },
    animations = {
        enabled = false,
    },
    misc = {
        disable_hyprland_logo = true,
        disable_splash_rendering = true,
        -- Session sounds are handled by waysounds, not the compositor.
        enable_swallow = false,
    },
    cursor = {
        -- Built-in full-output zoom (magnifies around the pointer).
        -- 1.0 = off. Stepped by the binds below, Omarchy-style.
        zoom_factor = 1.0,
    },
    xwayland = {
        -- Lazy XWayland, as in Omarchy's quattro branch: the X
        -- server starts when the first X11 client connects instead
        -- of sitting resident from login. The lazy keyword needs
        -- Hyprland 0.52+; this config targets 0.57.
        lazy = true,
    },
})

-- Zoom: SUPER+CTRL+Z steps in, SUPER+CTRL+ALT+Z resets -- the same
-- keys Omarchy uses. (Divergence from the MiracleWM config, whose
-- magnifier is a cursor lens on SUPER+ESC / SUPER+= / SUPER+-:
-- Hyprland's zoom is full-output and follows the pointer. Flagged
-- in wm-hyprland/README.md as a keymap-consistency item for Alek.)
local function zoom_step(delta)
    local z = hl.get_config("cursor:zoom_factor") or 1.0
    z = math.min(4.0, math.max(1.0, z + delta))
    hl.config({ cursor = { zoom_factor = z } })
end

hl.bind("SUPER + CTRL + Z", function() zoom_step(0.25) end,
    { repeating = true, description = "Zoom in" })
hl.bind("SUPER + CTRL + ALT + Z",
    function() hl.config({ cursor = { zoom_factor = 1.0 } }) end,
    { description = "Zoom reset" })
