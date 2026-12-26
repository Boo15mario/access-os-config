#!/bin/bash
# Migration 2026122601 -- upgrade the legacy MiracleWM default.
#
# The 2026-12-26 configuration release reworked the shipped
# MiracleWM default: keybinding planes, the access-os CLI binds, the
# magnifier section and this migration runner's own startup entry.
# Users whose ~/.config/miracle-wm/config.yaml is still the previous
# shipped default, byte for byte, get the new default in place; the
# old file is kept as config.yaml.bak.<timestamp>. A config the user
# has edited is never touched -- it is left alone and the fact is
# logged; `access-os config restore` remains the manual path.
#
# The legacy default is identified by its sha256: it is the
# /etc/skel/.config/miracle-wm/config.yaml shipped by
# access-os-config-wm releases up to 0.1.0-4 (the package's %post
# records the same hash as its legacy fallback).
#
# Idempotent: after a successful run the user's config is the new
# default, so a second run takes the "already current" path.

set -u

LEGACY_SHA256=371a3459f25f35e047847ad22bb9725470bb323434b61cceffdb78d93ec3793a
NEW_DEFAULT=/usr/share/access-os/wm/defaults/miracle-wm/config.yaml
DST="${XDG_CONFIG_HOME:-$HOME/.config}/miracle-wm/config.yaml"

log() { printf '%s\n' "$*"; }

if [ ! -f "$NEW_DEFAULT" ]; then
    log "2026122601: shipped default not found at $NEW_DEFAULT; skipping"
    exit 0
fi

if [ ! -f "$DST" ]; then
    mkdir -p "$(dirname "$DST")"
    cp "$NEW_DEFAULT" "$DST"
    log "2026122601: no existing config; seeded the shipped default"
    exit 0
fi

_cur=$(sha256sum "$DST" 2>/dev/null | awk '{print $1}')
_new=$(sha256sum "$NEW_DEFAULT" 2>/dev/null | awk '{print $1}')

if [ "$_cur" = "$_new" ]; then
    log "2026122601: config already matches the shipped default"
    exit 0
fi

if [ "$_cur" = "$LEGACY_SHA256" ]; then
    _bak="$DST.bak.$(date '+%Y%m%d%H%M%S')"
    cp -a "$DST" "$_bak" || { log "2026122601: backup to $_bak failed; leaving config untouched"; exit 1; }
    cp "$NEW_DEFAULT" "$DST" || { log "2026122601: installing the new default failed"; exit 1; }
    log "2026122601: upgraded the unmodified legacy default; previous version kept as $_bak"
    exit 0
fi

log "2026122601: config is user-modified; left untouched (access-os config restore is the manual path)"
exit 0
