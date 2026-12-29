#!/bin/bash
# Migration 2026122903 -- relaunch the waytray client after
# unlock.
#
# The Hyprland autostart started the waytray client bare
# (exec-once). The client exits when the session locks: its
# layer surface does not survive the lock transition. The
# daemon is unaffected, and a manual relaunch in the live
# session works, but nothing relaunches the client on
# unlock, so the tray stays empty for the rest of the
# session (observed on the Nix WM test host on Dec 29,
# 2026, in both the boot-test retest and the greeter-fix
# run).
#
# The obvious hook does not work in this stack: hypridle
# logs the lock and the unlock, but its unlock_cmd never
# fired for a waylock unlock -- idle-timeout lock followed
# by a password unlock, and loginctl unlock-session in
# both the locked and unlocked states, all tested on
# hypridle 0.1.9 on Dec 29, 2026 -- and logind never
# learns about the lock (LockedHint stays "no"). Release
# 12 therefore starts the client under a supervisor,
# /usr/libexec/access-os-waytray-supervise, which
# relaunches it whenever it exits, waiting out any active
# lock first. The client is single-instance in practice (a
# second launch exits at once), so the tray cannot double
# up.
#
# Carry-forward for existing users, following the
# 2026122902 pattern:
#   * A live autostart.lua still byte-identical to the
#     Release <=11 shipped default (sha256 below) is
#     replaced with the new default, the old file kept as
#     autostart.lua.bak.<timestamp>.
#   * A user-modified autostart.lua that still contains
#     the exact bare client exec line gets exactly that
#     line rewritten in place -- nothing else is touched --
#     with the same .bak.<timestamp> backup made first.
#   * Anything else is left untouched and logged.
#   * A missing autostart.lua needs no action: the seed
#     installs the shipped default at login.
#
# Idempotent: after a successful run no live autostart.lua
# contains the bare client exec line.

set -u

OLD_DEFAULT_SHA256=e0bce2cae20a6a188a7e45c9af62a11f5da69aa78582e05928b9629c6b56a3c6
SRC=/usr/share/access-os/wm-hyprland/defaults/hypr
DST="${XDG_CONFIG_HOME:-$HOME/.config}/hypr"
OLD_LINE='    hl.exec_cmd("waytray")'
NEW_LINE='    hl.exec_cmd("/usr/libexec/access-os-waytray-supervise")'

log() { printf '%s\n' "$*"; }

_f="$DST/accessos/autostart.lua"
if [ ! -f "$_f" ]; then
    log "2026122903: no live autostart.lua; the seed installs the corrected default at login"
    exit 0
fi

_stamp=$(date '+%Y%m%d%H%M%S')
_cur=$(sha256sum "$_f" 2>/dev/null | awk '{print $1}')
_new=$(sha256sum "$SRC/accessos/autostart.lua" 2>/dev/null | awk '{print $1}')

if [ "$_cur" = "$_new" ]; then
    log "2026122903: autostart.lua already matches the shipped default"
elif [ "$_cur" = "$OLD_DEFAULT_SHA256" ]; then
    if [ ! -f "$SRC/accessos/autostart.lua" ]; then
        log "2026122903: shipped defaults not found at $SRC; leaving autostart.lua untouched"
        exit 1
    fi
    cp -a "$_f" "$_f.bak.$_stamp" || { log "2026122903: backup to $_f.bak.$_stamp failed; leaving autostart.lua untouched"; exit 1; }
    cp "$SRC/accessos/autostart.lua" "$_f" || { log "2026122903: installing the new default failed"; exit 1; }
    log "2026122903: autostart.lua was the unmodified pre-Release-12 default; replaced (old kept as $_f.bak.$_stamp)"
elif grep -qF "$OLD_LINE" "$_f" 2>/dev/null; then
    cp -a "$_f" "$_f.bak.$_stamp" || { log "2026122903: backup to $_f.bak.$_stamp failed; leaving autostart.lua untouched"; exit 1; }
    _esc_old=$(printf '%s' "$OLD_LINE" | sed 's/[][\.*^$/]/\\&/g')
    _esc_new=$(printf '%s' "$NEW_LINE" | sed 's/[&|]/\\&/g')
    sed -i "s|^${_esc_old}\$|${_esc_new}|" "$_f" || exit 1
    if grep -qF "$OLD_LINE" "$_f"; then
        log "2026122903: rewrite did not take; leaving pending"
        exit 1
    fi
    log "2026122903: autostart.lua is user-modified; rewrote only the bare waytray client exec line in place (backup at $_f.bak.$_stamp)"
else
    log "2026122903: autostart.lua is user-modified and has no bare waytray client exec line; left untouched"
fi
exit 0
