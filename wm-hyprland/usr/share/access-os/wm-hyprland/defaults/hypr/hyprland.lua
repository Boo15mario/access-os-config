-- Access OS WM edition -- Hyprland session config (canonical shipped default)
--
-- Target: Hyprland 0.57+ (Lua config only; hyprland.conf is NOT read
-- by 0.57). This file is the package-owned default. The copy a user
-- actually runs lives in ~/.config/hypr/hyprland.lua (seeded from
-- here on first login by access-os-hyprland-seed, or via /etc/skel);
-- user edits belong in the ~/.config copy, never in this file --
-- same defaults/overrides discipline as the MiracleWM config
-- (see wm-hyprland/README.md).
--
-- Structure follows Omarchy's split (bindings / monitors / input /
-- looknfeel / autostart modules), because this edition's keymap
-- constitution -- the modifier planes -- comes from Omarchy.
-- Modules live in the accessos/ subdirectory and are loaded with
-- require() in a fixed order: look and input first, bindings last
-- so user overrides appended to their own hyprland.lua win.

require("accessos.monitors")
require("accessos.input")
require("accessos.looknfeel")
require("accessos.clipboard")
require("accessos.autostart")
require("accessos.bindings")
