#!/bin/bash
# Migration 2026122701 -- seed the Hyprland tree and fix the
# dead panel bindings.
#
# Two carry-forwards for existing users:
#
# 1. Seeding. A user coming from the MiracleWM edition (or an
#    install whose home predates this tree) may have no
#    ~/.config/hypr at all, and a file shipped after their
#    install may be missing. Every file in the shipped defaults
#    that is missing from the live config is copied in; existing
#    files are never overwritten by this step. (The session
#    launcher and the seed helper do the same at login; this
#    migration makes `access-os config migrate` sufficient on
#    its own.)
#
# 2. The panel bindings. Releases up to 0.1.0-8 bound
#    Super+Ctrl+V to `wayclip-panel` and Super+Ctrl+N to
#    `waynotify-panel`; neither command exists in any shipped
#    package (wayclip ships wayclip + wayclip-daemon, waynotify
#    ships waynotify + waynotify-client), so both keys were
#    dead. The real panel commands are `wayclip` (the client
#    binary opens the history window -- its own README binds
#    it exactly that way, and the MiracleWM config binds the
#    same command) and `waynotify-client` (the shipped GTK
#    history client).
#      * A live bindings.lua still byte-identical to the
#        Release <=8 shipped default (sha256 below) is
#        replaced with the new default, the old file kept as
#        bindings.lua.bak.<timestamp>.
#      * A user-modified bindings.lua that still names the
#        dead commands gets exactly those two command names
#        rewritten in place -- nothing else is touched -- with
#        the same .bak.<timestamp> backup made first.
#      * Anything else is left untouched and logged.
#
# Idempotent: after a successful run no live file names the
# dead commands and every shipped file is present, so a second
# run takes the untouched paths throughout.

set -u

OLD_DEFAULT_SHA256=663628f3cad9a6c5686445ed1dcffd3fb15524c7446f022516234c2bb7a94e80
SRC=/usr/share/access-os/wm-hyprland/defaults/hypr
DST="${XDG_CONFIG_HOME:-$HOME/.config}/hypr"

log() { printf '%s\n' "$*"; }

if [ ! -d "$SRC" ]; then
    log "2026122701: shipped defaults not found at $SRC; skipping"
    exit 0
fi

mkdir -p "$DST/accessos" || exit 1
_stamp=$(date '+%Y%m%d%H%M%S')

# 1. Seed missing files.
for _f in hyprland.lua hypridle.conf; do
    if [ ! -e "$DST/$_f" ]; then
        cp "$SRC/$_f" "$DST/$_f" || exit 1
        log "2026122701: seeded $_f"
    fi
done
for _s in "$SRC"/accessos/*.lua; do
    _f="accessos/$(basename "$_s")"
    if [ ! -e "$DST/$_f" ]; then
        cp "$_s" "$DST/$_f" || exit 1
        log "2026122701: seeded $_f"
    fi
done

# 2. Fix the panel bindings.
_b="$DST/accessos/bindings.lua"
if [ -f "$_b" ]; then
    _cur=$(sha256sum "$_b" 2>/dev/null | awk '{print $1}')
    _new=$(sha256sum "$SRC/accessos/bindings.lua" 2>/dev/null | awk '{print $1}')
    if [ "$_cur" = "$_new" ]; then
        log "2026122701: bindings.lua already matches the shipped default"
    elif [ "$_cur" = "$OLD_DEFAULT_SHA256" ]; then
        cp -a "$_b" "$_b.bak.$_stamp" || { log "2026122701: backup to $_b.bak.$_stamp failed; leaving bindings.lua untouched"; exit 1; }
        cp "$SRC/accessos/bindings.lua" "$_b" || { log "2026122701: installing the new default failed"; exit 1; }
        log "2026122701: bindings.lua was the unmodified pre-Release-9 default; replaced (old kept as $_b.bak.$_stamp)"
    elif grep -q -e 'wayclip-panel' -e 'waynotify-panel' "$_b" 2>/dev/null; then
        cp -a "$_b" "$_b.bak.$_stamp" || { log "2026122701: backup to $_b.bak.$_stamp failed; leaving bindings.lua untouched"; exit 1; }
        sed -i -e 's/waynotify-panel/waynotify-client/g' \
               -e 's/wayclip-panel/wayclip/g' "$_b" || exit 1
        log "2026122701: bindings.lua is user-modified; rewrote only the dead panel commands in place (backup at $_b.bak.$_stamp)"
    else
        log "2026122701: bindings.lua is user-modified and names no dead commands; left untouched"
    fi
fi
exit 0
