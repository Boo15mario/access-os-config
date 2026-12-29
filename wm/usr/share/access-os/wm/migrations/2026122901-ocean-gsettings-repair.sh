#!/bin/bash
# Migration 2026122901 -- complete the GSettings half of the
# Ocean sound-theme migration (MiracleWM tree).
#
# Migration 2026122801 selects the Ocean sound theme in two
# places: gtk-sound-theme-name in the GTK settings.ini files
# and org.gnome.desktop.sound theme-name. Its exit status
# only ever reflected the settings.ini half: when the
# GSettings half failed -- for example in a session where
# the org.gnome.desktop schemas are not reachable, so every
# gsettings call errors out -- the migration still recorded
# itself done, and the GSettings sound theme stayed
# "freedesktop" forever.
#
# This migration redoes the GSettings half honestly:
#   * theme already "ocean"   -> done (exit 0)
#   * a user-chosen theme     -> left alone, done (exit 0)
#   * "freedesktop" or unset  -> set to "ocean" and the
#     result is read back; done only when the read-back
#     confirms "ocean"
#   * the schema cannot be read, gsettings is missing, or
#     the set cannot be verified -> exit 1, so the
#     migration stays pending and is retried at the next
#     session instead of being recorded done on a failure
#     (the runner contract in ../migrations/README.md).
#
# Idempotent. The settings.ini half is not repeated here;
# 2026122801 already handled it and this migration is
# single-purpose.

set -u

THEME=ocean
OLD_DEFAULT=freedesktop

log() { printf '%s\n' "$*"; }

if ! command -v gsettings >/dev/null 2>&1; then
    log "2026122901: gsettings not found; leaving pending for a session that has it"
    exit 1
fi

if ! gsettings get org.gnome.desktop.sound theme-name >/dev/null 2>&1; then
    log "2026122901: org.gnome.desktop.sound schema not reachable in this session; leaving pending"
    exit 1
fi
_cur=$(gsettings get org.gnome.desktop.sound theme-name 2>/dev/null | tr -d "'\"[:space:]")

case "$_cur" in
    "$THEME")
        log "2026122901: GSettings sound theme is already $THEME"
        ;;
    "$OLD_DEFAULT"|"")
        if ! gsettings set org.gnome.desktop.sound theme-name "$THEME" 2>/dev/null; then
            log "2026122901: gsettings set failed; leaving pending"
            exit 1
        fi
        _now=$(gsettings get org.gnome.desktop.sound theme-name 2>/dev/null | tr -d "'\"[:space:]")
        if [ "$_now" != "$THEME" ]; then
            log "2026122901: set did not take (reads '$_now'); leaving pending"
            exit 1
        fi
        log "2026122901: GSettings sound theme set to $THEME (verified by read-back)"
        ;;
    *)
        log "2026122901: GSettings sound theme is '$_cur' (user-chosen); left alone"
        ;;
esac
exit 0
