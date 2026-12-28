#!/bin/bash
# Migration 2026122801 -- select the Ocean sound theme
# (MiracleWM tree).
#
# Release 10 switches the WM edition's GTK event sounds
# from the freedesktop sound theme to KDE's Ocean sound
# theme. The theme files live in /usr/share/sounds/ocean,
# installed by the WM images from the distro
# ocean-sound-theme package; this migration selects the
# theme for the user:
#
#   * the org.gnome.desktop.sound theme-name GSettings
#     key (read by GTK 4 through the settings portal and
#     by GSettings-based consumers), and
#   * gtk-sound-theme-name in ~/.config/gtk-3.0/
#     settings.ini and ~/.config/gtk-4.0/settings.ini
#     (read directly by GTK 3 and GTK 4 -- Caja is GTK 3).
#
# A theme the user picked themselves is never
# overridden: the GSettings key only moves when it still
# holds the old "freedesktop" default, and a settings.ini
# that already names a sound theme is left untouched.
# An edited settings.ini is backed up to
# <file>.bak.<timestamp> first.
#
# The session sounds (boot, login, shutdown, log off)
# are not event sounds and do not change: they keep the
# files in /usr/share/sounds/access-os/, played by
# access-os-sound-play. waysounds' window-event sounds
# are its own synth defaults / user config, also
# unchanged.
#
# Idempotent: once the theme reads "ocean" everywhere
# this migration looks, every path below is a no-op.

set -u

THEME=ocean
OLD_DEFAULT=freedesktop

log() { printf '%s\n' "$*"; }

# --- GSettings -------------------------------------------------
if command -v gsettings >/dev/null 2>&1; then
    _cur=$(gsettings get org.gnome.desktop.sound theme-name 2>/dev/null | tr -d "'\"[:space:]")
    case "$_cur" in
        "$THEME")
            log "2026122801: GSettings sound theme is already $THEME"
            ;;
        "$OLD_DEFAULT"|"")
            if gsettings set org.gnome.desktop.sound theme-name "$THEME" 2>/dev/null; then
                log "2026122801: GSettings sound theme set to $THEME"
            else
                log "2026122801: gsettings set failed; GSettings theme left unchanged"
            fi
            ;;
        *)
            log "2026122801: GSettings sound theme is '$_cur' (user-chosen); left alone"
            ;;
    esac
else
    log "2026122801: gsettings not found; skipping the GSettings key"
fi

# --- GTK settings.ini -------------------------------------------
_stamp=$(date '+%Y%m%d%H%M%S')
_cfg="${XDG_CONFIG_HOME:-$HOME/.config}"

_set_ini() {
    # $1 = path of a GTK settings.ini
    _f="$1"
    if [ ! -f "$_f" ]; then
        mkdir -p "$(dirname "$_f")" || return 1
        printf '[Settings]\ngtk-sound-theme-name=%s\n' "$THEME" >"$_f" || return 1
        log "2026122801: created $_f with gtk-sound-theme-name=$THEME"
        return 0
    fi
    _val=$(sed -n 's/^[[:space:]]*gtk-sound-theme-name[[:space:]]*=[[:space:]]*//p' "$_f" | head -n 1 | tr -d '[:space:]')
    if [ -n "$_val" ]; then
        if [ "$_val" = "$THEME" ]; then
            log "2026122801: $_f already selects $THEME"
        else
            log "2026122801: $_f selects '$_val' (user-chosen); left alone"
        fi
        return 0
    fi
    cp -a "$_f" "$_f.bak.$_stamp" || { log "2026122801: backup of $_f failed; left untouched"; return 1; }
    if grep -q '^\[Settings\]' "$_f"; then
        sed -i '0,/^\[Settings\]/s//[Settings]\ngtk-sound-theme-name='"$THEME"'/' "$_f" || return 1
        log "2026122801: added gtk-sound-theme-name=$THEME to $_f (backup at $_f.bak.$_stamp)"
    else
        printf '\n[Settings]\ngtk-sound-theme-name=%s\n' "$THEME" >>"$_f" || return 1
        log "2026122801: appended [Settings] gtk-sound-theme-name=$THEME to $_f (backup at $_f.bak.$_stamp)"
    fi
    return 0
}

_rc=0
_set_ini "$_cfg/gtk-3.0/settings.ini" || _rc=1
_set_ini "$_cfg/gtk-4.0/settings.ini" || _rc=1
exit $_rc
