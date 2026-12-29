#!/bin/bash
# Migration 2026122902 -- fix the Hyprland autostart's sound
# entries.
#
# Releases up to 0.1.0-10 started `waysounds` from the
# Hyprland autostart. waysounds speaks only MiracleWM's
# i3-IPC socket (it looks for miracle-wm-ipc.*.sock in
# $XDG_RUNTIME_DIR); under Hyprland there is no such socket,
# so it exited immediately on every login, on every track.
# The autostart comment also credited waysounds with the
# login sound, which it never played even under MiracleWM:
# the login sound there is a separate startup one-shot,
# `access-os-sound-play --wait-for-audio 15 login`.
#
# Release 11 corrects the shipped default autostart.lua:
# the waysounds exec is replaced by that same sound-play
# one-shot, so the Hyprland session gets its login sound
# and no longer starts a daemon that cannot run. (Window
# and workspace event sounds under Hyprland remain
# unimplemented; waysounds keeps working in the MiracleWM
# tree, whose startup list is unchanged.)
#
# Carry-forward for existing users, following the
# 2026122701 pattern:
#   * A live autostart.lua still byte-identical to the
#     Release <=10 shipped default (sha256 below) is
#     replaced with the new default, the old file kept as
#     autostart.lua.bak.<timestamp>.
#   * A user-modified autostart.lua that still contains
#     the exact waysounds exec line gets exactly that line
#     rewritten in place -- nothing else is touched --
#     with the same .bak.<timestamp> backup made first.
#   * Anything else is left untouched and logged.
#   * A missing autostart.lua needs no action: the seed
#     installs the shipped default at login.
#
# Idempotent: after a successful run no live autostart.lua
# contains the waysounds exec line.

set -u

OLD_DEFAULT_SHA256=fbd78e8c0b91da70f38c1672982a05079584c4d448cd80ac4f0d22de14eccd3f
SRC=/usr/share/access-os/wm-hyprland/defaults/hypr
DST="${XDG_CONFIG_HOME:-$HOME/.config}/hypr"
OLD_LINE='    hl.exec_cmd("waysounds")'
NEW_LINE='    hl.exec_cmd("/usr/libexec/access-os-sound-play --wait-for-audio 15 login")'

log() { printf '%s\n' "$*"; }

_f="$DST/accessos/autostart.lua"
if [ ! -f "$_f" ]; then
    log "2026122902: no live autostart.lua; the seed installs the corrected default at login"
    exit 0
fi

_stamp=$(date '+%Y%m%d%H%M%S')
_cur=$(sha256sum "$_f" 2>/dev/null | awk '{print $1}')
_new=$(sha256sum "$SRC/accessos/autostart.lua" 2>/dev/null | awk '{print $1}')

if [ "$_cur" = "$_new" ]; then
    log "2026122902: autostart.lua already matches the shipped default"
elif [ "$_cur" = "$OLD_DEFAULT_SHA256" ]; then
    if [ ! -f "$SRC/accessos/autostart.lua" ]; then
        log "2026122902: shipped defaults not found at $SRC; leaving autostart.lua untouched"
        exit 1
    fi
    cp -a "$_f" "$_f.bak.$_stamp" || { log "2026122902: backup to $_f.bak.$_stamp failed; leaving autostart.lua untouched"; exit 1; }
    cp "$SRC/accessos/autostart.lua" "$_f" || { log "2026122902: installing the new default failed"; exit 1; }
    log "2026122902: autostart.lua was the unmodified pre-Release-11 default; replaced (old kept as $_f.bak.$_stamp)"
elif grep -qF "$OLD_LINE" "$_f" 2>/dev/null; then
    cp -a "$_f" "$_f.bak.$_stamp" || { log "2026122902: backup to $_f.bak.$_stamp failed; leaving autostart.lua untouched"; exit 1; }
    _esc_old=$(printf '%s' "$OLD_LINE" | sed 's/[][\.*^$/]/\\&/g')
    _esc_new=$(printf '%s' "$NEW_LINE" | sed 's/[&|]/\\&/g')
    sed -i "s|^${_esc_old}\$|${_esc_new}|" "$_f" || exit 1
    if grep -qF "$OLD_LINE" "$_f"; then
        log "2026122902: rewrite did not take; leaving pending"
        exit 1
    fi
    log "2026122902: autostart.lua is user-modified; rewrote only the waysounds exec line in place (backup at $_f.bak.$_stamp)"
else
    log "2026122902: autostart.lua is user-modified and has no waysounds exec line; left untouched"
fi
exit 0
