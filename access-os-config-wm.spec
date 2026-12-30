Name:           access-os-config-wm
Version:        0.1.0
Release:        13%{?dist}
Summary:        Access OS WM edition session configuration (greetd, MiracleWM and Hyprland defaults)

# MIT: code/config and login.wav (Boo15mario's own recording).
# GPL-2.0-only: system-boot.oga and system-shutdown.oga, credited to
# The Pidgin developers under GPLv2 in upstream freedesktop 0.8 CREDITS.
# Owner accepted that evidence on 2026-12-23; see sounds README for waiver.
License:        MIT AND GPL-2.0-only
URL:            https://github.com/Boo15mario/access-os-config
Source0:        %{name}-%{version}.tar.gz

BuildArch:      noarch
# %{_presetdir} is defined by systemd-rpm-macros; without this
# the COPR mock buildroot leaves it unexpanded (Release 7
# build fix -- the same fix as waygreet Release 3).
BuildRequires:  systemd-rpm-macros
BuildRequires:  python3
Requires:       python3
Requires:       hypr-access-announcer

%description
System configuration files for the Access OS WM edition, from the
wm/ subtree of Boo15mario/access-os-config. The canonical copies
are installed under /usr/share/access-os-config-wm/etc/... and a
post-install scriptlet places them at their system paths:

  * /etc/greetd/config.toml — greetd runs the waygreet greeter
    under cage with a D-Bus session, via the
    /usr/libexec/access-os-greeter-session wrapper.
  * /etc/greetd/waygreet.toml — waygreet settings for the greeter
    session (Orca and PipeWire at the greeter).
  * /etc/skel/.config/miracle-wm/config.yaml — the default
    MiracleWM session configuration seeded into new users' homes:
    the Access OS GTK shell (wayshell) instead of the stock
    QuickShell/DMS shell, the waytray / waynotify / waysounds
    session daemons, Orca autostart, the waylock lock keybind and
    the wayosd-announced volume/brightness keys.

Release 2 adds the session sounds (boot, login, shutdown and log
off). The sound files are owned directly under
/usr/share/sounds/access-os/ (system-boot.oga and
system-shutdown.oga are placeholders from the freedesktop sound
theme; login.wav is the Access OS login sound from the
access-os-config repository), together with the player helper
/usr/libexec/access-os-sound-play, the greeter wrapper and log-off
action in /usr/libexec, and the access-os-shutdown-sound systemd
service, whose stop at the start of the shutdown sequence plays
the shutdown sound. The post-install scriptlet places those files
at their system paths too and enables the shutdown-sound service
with a wants symlink, the same belt-and-braces enablement the WM
image's config.sh uses for greetd; the erase scriptlet removes
them again.

The files are placed by scriptlet rather than owned directly
because /etc/greetd/config.toml is already owned by the greetd
package itself; owning it here too would be an RPM file conflict.
Placement is hardened (Release 3): every file is written to a
temporary file in the destination directory with explicit
root:root ownership and mode and then atomically renamed into
place, so a destination symlink is replaced, never followed.
For the three configuration files (the two greetd files and the
MiracleWM skeleton config) the scriptlet records the sha256 of
what it placed in /usr/share/access-os-config-wm/placed.sha256.
On install or upgrade, a destination that is absent or still
matches the recorded placed hash is (re)placed; a destination
the administrator modified (or a foreign pre-existing file) is
never overwritten -- it is backed up to
<path>.access-os-config-wm-backup if no backup exists yet (and
left untouched if that backup fails), and the new canonical
version is placed at <path>.access-os-config-wm-new for the
administrator to merge. On erase, a placed configuration that
is still unmodified is removed and its backup, if any, is
restored; an administrator-modified configuration is left in
place, so installing and removing this package leaves the
greetd configuration as it was found.

Release 4 ships /usr/lib/systemd/system-preset/
99-access-os.preset (an owned file, not placed by scriptlet)
enabling greetd.service, access-os-shutdown-sound.service and
waydroid-container.service. systemd applies the preset policy
on first boot and Fedora's presets disable every unit no
preset file mentions; in the first WM ISO (2026-12-23) that
deleted the hand-made enablement symlinks and greetd never
started at boot. Release 4 also corrects the greetd
configuration note: the live image no longer appends a root
[initial_session] block either -- it pre-empted the greeter in
the same smoke test -- so the live image's config.sh now
writes this same configuration.

Release 5 adds the access-os command and the configuration
system under /usr/share/access-os/wm. The MiracleWM default
gains keybinding planes (Super: system, Super+Shift:
applications, Super+Ctrl: panels and session actions,
Super+Ctrl+Alt: notices and toggles) and a documented
magnifier section, shipped disabled. The access-os command
provides the hotkey reference (a GTK list on Super+K), the
session lock, the do-not-disturb, stay-awake and night-light
toggles with flag-file state, spoken time, date and battery
notices, and the config restore and migrate subcommands; the
hotkeys call the same commands. The shipped default also
lives at /usr/share/access-os/wm/defaults/miracle-wm/
config.yaml as the restore source, and update migrations
under /usr/share/access-os/wm/migrations carry existing
users' configuration forward: migration 2026122601 upgrades
a home still on the unmodified pre-Release-5 default (the
same sha256 the scriptlet's legacy fallback records) and
leaves user-modified configurations untouched.

Release 6 makes Caja (MATE's file manager) the WM edition's
default file manager (Alek's Stage E decision, 2026-12-26).
Two compositor-agnostic defaults ship: a system mimeapps.list
(/usr/share/applications/mimeapps.list) naming
caja-folder-handler as the default handler for inode/directory
and application/x-mate-saved-search, and a GSettings override
(/usr/share/glib-2.0/schemas/60-access-os-caja.gschema.override)
keeping Caja from ever drawing desktop icons in the WM session
(the org.mate.background show-desktop-icons key Caja itself
consults is off, and every Caja desktop icon is hidden). The
post-install scriptlet places both files and recompiles the
GSettings schemas; the erase scriptlet removes them and
recompiles again. The file-manager keybinding is deliberately
not part of this release: the edition is moving to a shared
Hyprland configuration, and the binding lands there.

Release 7 adds the Hyprland edition configuration, from the
wm-hyprland/ subtree of the same repository (the compositor
switch, 2026-12-26: the WM edition moves from MiracleWM to
Hyprland on both tracks; the MiracleWM configuration above is
unchanged and still ships). The shipped Hyprland defaults
(hyprland.lua with its accessos/*.lua modules, plus
hypridle.conf) live at /usr/share/access-os/wm-hyprland/
defaults/hypr/ as the seed and restore source, with the
tree's hotkeys.txt and migrations README beside them. The
same defaults are placed at /etc/skel/.config/hypr/ with the
same hash-tracked, administrator-preserving placement as the
other configuration files, so new users start on the Access
OS Hyprland configuration. The session launcher
/usr/bin/access-os-hyprland-session seeds a missing user
configuration from the defaults (via
/usr/libexec/access-os-hyprland-seed) and then execs
Hyprland. The greetd session entry
/usr/share/wayland-sessions/accessos-hyprland.desktop is an
owned file -- no other package owns that name -- and points
greetd and waygreet at the launcher.

Release 10 selects KDE's Ocean sound theme for the
WM edition's GTK event sounds. The theme files ship
in the distro ocean-sound-theme package (added to
the WM images with this release) under
/usr/share/sounds/ocean. A new migration in each
tree, 2026122801, points the session at the theme:
the org.gnome.desktop.sound theme-name key and
gtk-sound-theme-name in the GTK 3 and GTK 4
settings.ini files. A sound theme the user picked
themselves is never overridden -- the GSettings key
only moves off its old "freedesktop" default, and a
settings.ini that already names a theme is left
alone; edited files keep a timestamped .bak. The
session sounds (boot, login, shutdown, log off) are
unchanged: they keep the files in
/usr/share/sounds/access-os/.

Release 9 clears the two leftovers of the Release 8 fix
pass. The Hyprland panel keys are rebound to the commands
the components actually ship: Super+Ctrl+V runs wayclip
(the client binary opens the clipboard history window)
and Super+Ctrl+N runs waynotify-client (the shipped GTK
notification history client); Releases 7-8 bound
wayclip-panel and waynotify-panel, which exist in no
shipped package, so both keys were dead. The access-os
command and the migration runner are generalised across
the two WM trees: hotkeys shows the running session's
tree, config migrate runs the migration machinery for
that tree (an explicit hyprland or miraclewm argument
wins), the shared runner takes the tree as an argument
(no argument keeps the MiracleWM behaviour its startup
entry relies on), and the seed helper runs pending
Hyprland migrations at session start. The first Hyprland
migration, 2026122701, seeds any missing config files
and carries existing bindings.lua files forward -- an
unmodified pre-Release-9 default is replaced with the
old file kept as a timestamped .bak; a user-modified
file gets only the two dead command names rewritten,
also with a .bak first.

Release 8 fixes three defects found in the Release 7
session proof (2026-12-27). The Hyprland autostart now
starts the waytray and wayclip daemons before their
clients: neither daemon is activatable (their packages
ship no D-Bus service or systemd unit files), so a client
started alone failed -- waytray's client showed a
"Failed to get items:
org.freedesktop.DBus.Error.ServiceUnknown" banner at
session start, and wayclip's client had no daemon socket
to talk to. The MiracleWM startup_apps have always
carried the daemons; the Hyprland autostart missed them.
And access-os config restore now restores the Hyprland
configuration from the defaults above -- the restore
source Release 7 already named -- replacing the live
files under ~/.config/hypr/ and keeping each replaced
file as <name>.bak.<timestamp>; in Release 7 it still
restored the MiracleWM config.yaml, and its help line
still said so.

This package is built for Access OS, a Fedora Remix. It is not
provided or supported by the Fedora Project.

%prep
%autosetup -n %{name}-%{version}

%build
# Nothing to build - configuration files, installed as-is.

%install
install -d %{buildroot}%{_datadir}/%{name}/etc/greetd
install -p -m 0644 wm/etc/greetd/config.toml \
    %{buildroot}%{_datadir}/%{name}/etc/greetd/config.toml
install -p -m 0644 wm/etc/greetd/waygreet.toml \
    %{buildroot}%{_datadir}/%{name}/etc/greetd/waygreet.toml
install -d %{buildroot}%{_datadir}/%{name}/etc/skel/.config/miracle-wm
install -p -m 0644 wm/etc/skel/.config/miracle-wm/config.yaml \
    %{buildroot}%{_datadir}/%{name}/etc/skel/.config/miracle-wm/config.yaml
install -d %{buildroot}%{_datadir}/%{name}/usr/share/sounds/access-os
install -p -m 0644 wm/usr/share/sounds/access-os/system-boot.oga \
                   wm/usr/share/sounds/access-os/login.wav \
                   wm/usr/share/sounds/access-os/system-shutdown.oga \
                   wm/usr/share/sounds/access-os/README.md \
    %{buildroot}%{_datadir}/%{name}/usr/share/sounds/access-os/
install -d %{buildroot}%{_datadir}/%{name}/usr/libexec
install -p -m 0755 wm/usr/libexec/access-os-sound-play \
                   wm/usr/libexec/access-os-greeter-session \
                   wm/usr/libexec/access-os-logoff \
                   wm/usr/libexec/access-os-hotkeys \
                   wm/usr/libexec/access-os-wm-migrate \
    %{buildroot}%{_datadir}/%{name}/usr/libexec/
install -d %{buildroot}%{_datadir}/%{name}/usr/bin
install -p -m 0755 wm/usr/bin/access-os \
    %{buildroot}%{_datadir}/%{name}/usr/bin/access-os
install -d %{buildroot}%{_datadir}/%{name}/usr/share/access-os/wm/defaults/miracle-wm
install -d %{buildroot}%{_datadir}/%{name}/usr/share/access-os/wm/migrations
install -p -m 0644 wm/usr/share/access-os/wm/README.md \
                   wm/usr/share/access-os/wm/hotkeys.txt \
    %{buildroot}%{_datadir}/%{name}/usr/share/access-os/wm/
install -p -m 0644 wm/usr/share/access-os/wm/defaults/miracle-wm/config.yaml \
    %{buildroot}%{_datadir}/%{name}/usr/share/access-os/wm/defaults/miracle-wm/config.yaml
install -p -m 0644 wm/usr/share/access-os/wm/migrations/README.md \
    %{buildroot}%{_datadir}/%{name}/usr/share/access-os/wm/migrations/README.md
install -p -m 0755 wm/usr/share/access-os/wm/migrations/2026122601-upgrade-legacy-default.sh \
    %{buildroot}%{_datadir}/%{name}/usr/share/access-os/wm/migrations/2026122601-upgrade-legacy-default.sh
install -p -m 0755 wm/usr/share/access-os/wm/migrations/2026122801-ocean-sound-theme.sh \
    %{buildroot}%{_datadir}/%{name}/usr/share/access-os/wm/migrations/2026122801-ocean-sound-theme.sh
install -d %{buildroot}%{_datadir}/%{name}/usr/lib/systemd/system
install -p -m 0644 wm/usr/lib/systemd/system/access-os-shutdown-sound.service \
    %{buildroot}%{_datadir}/%{name}/usr/lib/systemd/system/
install -d %{buildroot}%{_presetdir}
install -p -m 0644 wm/usr/lib/systemd/system-preset/99-access-os.preset \
    %{buildroot}%{_presetdir}/99-access-os.preset
install -d %{buildroot}%{_datadir}/%{name}/usr/share/applications
install -p -m 0644 wm/usr/share/applications/mimeapps.list \
    %{buildroot}%{_datadir}/%{name}/usr/share/applications/mimeapps.list
install -d %{buildroot}%{_datadir}/%{name}/usr/share/glib-2.0/schemas
install -p -m 0644 wm/usr/share/glib-2.0/schemas/60-access-os-caja.gschema.override \
    %{buildroot}%{_datadir}/%{name}/usr/share/glib-2.0/schemas/60-access-os-caja.gschema.override
install -d %{buildroot}%{_datadir}/%{name}/etc/skel/.config/hypr/accessos
install -p -m 0644 wm-hyprland/etc/skel/.config/hypr/hyprland.lua \
                   wm-hyprland/etc/skel/.config/hypr/hypridle.conf \
    %{buildroot}%{_datadir}/%{name}/etc/skel/.config/hypr/
install -p -m 0644 wm-hyprland/etc/skel/.config/hypr/accessos/autostart.lua \
                   wm-hyprland/etc/skel/.config/hypr/accessos/bindings.lua \
                   wm-hyprland/etc/skel/.config/hypr/accessos/clipboard.lua \
                   wm-hyprland/etc/skel/.config/hypr/accessos/input.lua \
                   wm-hyprland/etc/skel/.config/hypr/accessos/looknfeel.lua \
                   wm-hyprland/etc/skel/.config/hypr/accessos/monitors.lua \
    %{buildroot}%{_datadir}/%{name}/etc/skel/.config/hypr/accessos/
install -d %{buildroot}%{_datadir}/%{name}/usr/share/access-os/wm-hyprland/defaults/hypr/accessos
install -d %{buildroot}%{_datadir}/%{name}/usr/share/access-os/wm-hyprland/migrations
install -p -m 0644 wm-hyprland/usr/share/access-os/wm-hyprland/defaults/hypr/hyprland.lua \
                   wm-hyprland/usr/share/access-os/wm-hyprland/defaults/hypr/hypridle.conf \
    %{buildroot}%{_datadir}/%{name}/usr/share/access-os/wm-hyprland/defaults/hypr/
install -p -m 0644 wm-hyprland/usr/share/access-os/wm-hyprland/defaults/hypr/accessos/autostart.lua \
                   wm-hyprland/usr/share/access-os/wm-hyprland/defaults/hypr/accessos/bindings.lua \
                   wm-hyprland/usr/share/access-os/wm-hyprland/defaults/hypr/accessos/clipboard.lua \
                   wm-hyprland/usr/share/access-os/wm-hyprland/defaults/hypr/accessos/input.lua \
                   wm-hyprland/usr/share/access-os/wm-hyprland/defaults/hypr/accessos/looknfeel.lua \
                   wm-hyprland/usr/share/access-os/wm-hyprland/defaults/hypr/accessos/monitors.lua \
    %{buildroot}%{_datadir}/%{name}/usr/share/access-os/wm-hyprland/defaults/hypr/accessos/
install -p -m 0644 wm-hyprland/usr/share/access-os/wm-hyprland/hotkeys.txt \
    %{buildroot}%{_datadir}/%{name}/usr/share/access-os/wm-hyprland/hotkeys.txt
install -p -m 0644 wm-hyprland/usr/share/access-os/wm-hyprland/migrations/README.md \
    %{buildroot}%{_datadir}/%{name}/usr/share/access-os/wm-hyprland/migrations/README.md
install -p -m 0755 wm-hyprland/usr/share/access-os/wm-hyprland/migrations/2026122701-fix-panel-bindings.sh \
    %{buildroot}%{_datadir}/%{name}/usr/share/access-os/wm-hyprland/migrations/2026122701-fix-panel-bindings.sh
install -p -m 0755 wm-hyprland/usr/share/access-os/wm-hyprland/migrations/2026122801-ocean-sound-theme.sh \
    %{buildroot}%{_datadir}/%{name}/usr/share/access-os/wm-hyprland/migrations/2026122801-ocean-sound-theme.sh
install -p -m 0755 wm-hyprland/usr/bin/access-os-hyprland-session \
    %{buildroot}%{_datadir}/%{name}/usr/bin/access-os-hyprland-session
install -p -m 0755 wm-hyprland/usr/libexec/access-os-hyprland-seed \
    %{buildroot}%{_datadir}/%{name}/usr/libexec/access-os-hyprland-seed
install -d %{buildroot}%{_datadir}/wayland-sessions
install -p -m 0644 wm-hyprland/usr/share/wayland-sessions/accessos-hyprland.desktop \
    %{buildroot}%{_datadir}/wayland-sessions/accessos-hyprland.desktop

install -p -m 0755 wm/usr/share/access-os/wm/migrations/2026122901-ocean-gsettings-repair.sh \
    %{buildroot}%{_datadir}/%{name}/usr/share/access-os/wm/migrations/2026122901-ocean-gsettings-repair.sh
install -p -m 0755 wm-hyprland/usr/share/access-os/wm-hyprland/migrations/2026122901-ocean-gsettings-repair.sh \
    %{buildroot}%{_datadir}/%{name}/usr/share/access-os/wm-hyprland/migrations/2026122901-ocean-gsettings-repair.sh
install -p -m 0755 wm-hyprland/usr/share/access-os/wm-hyprland/migrations/2026122902-fix-autostart-login-sound.sh \
    %{buildroot}%{_datadir}/%{name}/usr/share/access-os/wm-hyprland/migrations/2026122902-fix-autostart-login-sound.sh
install -p -m 0755 wm-hyprland/usr/share/access-os/wm-hyprland/migrations/2026122903-fix-waytray-relaunch.sh \
    %{buildroot}%{_datadir}/%{name}/usr/share/access-os/wm-hyprland/migrations/2026122903-fix-waytray-relaunch.sh
install -p -m 0755 wm-hyprland/usr/libexec/access-os-waytray-supervise \
    %{buildroot}%{_datadir}/%{name}/usr/libexec/access-os-waytray-supervise

install -p -m 0755 wm-hyprland/usr/libexec/access-os-hypr-access-load \
    %{buildroot}%{_datadir}/%{name}/usr/libexec/access-os-hypr-access-load

install -p -m 0755 wm-hyprland/usr/share/access-os/wm-hyprland/migrations/2026123001-hypr-access-autostart.sh \
    %{buildroot}%{_datadir}/%{name}/usr/share/access-os/wm-hyprland/migrations/2026123001-hypr-access-autostart.sh

%check
python3 tests/test-release13.py

%post
# Hardened placement (Hermes review findings #9 and #10).
# Every file is installed to a temporary file in the destination
# directory with explicit root:root ownership and mode, then
# atomically renamed over the destination, so an existing
# destination symlink is replaced, never followed, and no placed
# file keeps a prior owner or mode.
_aocwm_state=%{_datadir}/%{name}/placed.sha256
_aocwm_newstate=""
if [ -d "%{_datadir}/%{name}" ]; then
    _aocwm_newstate=$(mktemp "%{_datadir}/%{name}/.placed.XXXXXX" 2>/dev/null) || _aocwm_newstate=""
fi
# _aocwm_place SRC DST MODE -- unconditional atomic placement.
_aocwm_place() {
    _src="$1"; _dst="$2"; _mode="$3"
    _dir=$(dirname "$_dst")
    mkdir -p "$_dir" || return 0
    _tmp=$(mktemp "$_dir/.aocwm.XXXXXX" 2>/dev/null) || return 0
    rm -f "$_tmp"
    if install -o root -g root -m "$_mode" "$_src" "$_tmp" 2>/dev/null; then
        mv -f "$_tmp" "$_dst" 2>/dev/null || rm -f "$_tmp"
    else
        rm -f "$_tmp"
    fi
    return 0
}
# _aocwm_hash FILE -- sha256 of a regular file, empty otherwise.
_aocwm_hash() {
    if [ -f "$1" ] && [ ! -L "$1" ]; then
        sha256sum "$1" 2>/dev/null | awk '{print $1}'
    fi
    return 0
}
# _aocwm_prev DST -- hash recorded for DST by a previous %post.
# Releases before Release 3 kept no state file; as a fallback, the
# sha256 of each Release 2 canonical file counts as previously
# placed, so an unmodified Release 2 placement upgrades cleanly
# while a modified one is preserved like any other admin edit.
_aocwm_prev() {
    _h=""
    if [ -f "$_aocwm_state" ]; then
        _h=$(awk -v p="$1" '$2 == p { h = $1 } END { print h }' \
            "$_aocwm_state" 2>/dev/null)
    fi
    if [ -z "$_h" ]; then
        case "$1" in
            /etc/greetd/config.toml)
                _h=8c8ba24ac392da02f6dd655e3a8494c0f2a8310d3a855c93f56efb5ebbf353b7 ;;
            /etc/greetd/waygreet.toml)
                _h=63b12a1d3fe1cddeebff8bf720f360bc394eac60898501de4264867372380c62 ;;
            /etc/skel/.config/miracle-wm/config.yaml)
                _h=371a3459f25f35e047847ad22bb9725470bb323434b61cceffdb78d93ec3793a ;;
        esac
    fi
    echo "$_h"
    return 0
}
# _aocwm_config SRC DST -- admin-preserving placement for the
# three configuration files; records the placed hash (or the
# previously recorded one, when the destination is preserved)
# in the new state file.
_aocwm_config() {
    _src="$1"; _dst="$2"
    _newhash=$(_aocwm_hash "$_src")
    _prevhash=$(_aocwm_prev "$_dst")
    _curhash=$(_aocwm_hash "$_dst")
    if [ ! -e "$_dst" ] && [ ! -L "$_dst" ]; then
        _aocwm_place "$_src" "$_dst" 0644
        [ "$(_aocwm_hash "$_dst")" = "$_newhash" ] && \
            echo "$_newhash  $_dst" >> "$_aocwm_newstate"
    elif [ -n "$_curhash" ] && [ "$_curhash" = "$_newhash" ]; then
        chown root:root "$_dst" 2>/dev/null || :
        chmod 0644 "$_dst" 2>/dev/null || :
        echo "$_newhash  $_dst" >> "$_aocwm_newstate"
    elif [ -n "$_prevhash" ] && [ -n "$_curhash" ] \
         && [ "$_curhash" = "$_prevhash" ]; then
        # Unmodified since we placed it: safe to replace.
        _aocwm_place "$_src" "$_dst" 0644
        [ "$(_aocwm_hash "$_dst")" = "$_newhash" ] && \
            echo "$_newhash  $_dst" >> "$_aocwm_newstate"
    else
        # Administrator-modified or foreign file: never overwrite.
        # Back it up once; if the backup fails, leave the
        # destination untouched and skip this file.
        _backup="$_dst.access-os-config-wm-backup"
        _skip=0
        if [ ! -e "$_backup" ] && [ ! -L "$_backup" ]; then
            cp -a "$_dst" "$_backup" 2>/dev/null || _skip=1
            if [ "$_skip" -eq 0 ]; then
                [ -e "$_backup" ] || [ -L "$_backup" ] || _skip=1
            fi
            [ "$_skip" -eq 1 ] && rm -f "$_backup" 2>/dev/null
        fi
        if [ "$_skip" -eq 0 ]; then
            _aocwm_place "$_src" \
                "$_dst.access-os-config-wm-new" 0644
        fi
        [ -n "$_prevhash" ] && \
            echo "$_prevhash  $_dst" >> "$_aocwm_newstate"
    fi
    return 0
}
_aocwm_config %{_datadir}/%{name}/etc/greetd/config.toml \
              /etc/greetd/config.toml
_aocwm_config %{_datadir}/%{name}/etc/greetd/waygreet.toml \
              /etc/greetd/waygreet.toml
_aocwm_config %{_datadir}/%{name}/etc/skel/.config/miracle-wm/config.yaml \
              /etc/skel/.config/miracle-wm/config.yaml
_aocwm_config %{_datadir}/%{name}/etc/skel/.config/hypr/hyprland.lua \
              /etc/skel/.config/hypr/hyprland.lua
_aocwm_config %{_datadir}/%{name}/etc/skel/.config/hypr/hypridle.conf \
              /etc/skel/.config/hypr/hypridle.conf
for _s in autostart.lua bindings.lua clipboard.lua input.lua looknfeel.lua monitors.lua; do
    _aocwm_config "%{_datadir}/%{name}/etc/skel/.config/hypr/accessos/$_s" \
                  "/etc/skel/.config/hypr/accessos/$_s"
done
if [ -n "$_aocwm_newstate" ] && [ -e "$_aocwm_newstate" ]; then
    chmod 0644 "$_aocwm_newstate" 2>/dev/null || :
    chown root:root "$_aocwm_newstate" 2>/dev/null || :
    mv -f "$_aocwm_newstate" "$_aocwm_state" 2>/dev/null || \
        rm -f "$_aocwm_newstate"
fi
for _s in system-boot.oga login.wav system-shutdown.oga README.md; do
    _aocwm_place "%{_datadir}/%{name}/usr/share/sounds/access-os/$_s" \
                 "/usr/share/sounds/access-os/$_s" 0644
done
for _s in access-os-sound-play access-os-greeter-session access-os-logoff access-os-hotkeys access-os-wm-migrate; do
    _aocwm_place "%{_datadir}/%{name}/usr/libexec/$_s" \
                 "/usr/libexec/$_s" 0755
done
_aocwm_place "%{_datadir}/%{name}/usr/bin/access-os" \
             "/usr/bin/access-os" 0755
for _s in README.md hotkeys.txt; do
    _aocwm_place "%{_datadir}/%{name}/usr/share/access-os/wm/$_s" \
                 "/usr/share/access-os/wm/$_s" 0644
done
_aocwm_place %{_datadir}/%{name}/usr/share/access-os/wm/defaults/miracle-wm/config.yaml \
             /usr/share/access-os/wm/defaults/miracle-wm/config.yaml 0644
_aocwm_place %{_datadir}/%{name}/usr/share/access-os/wm/migrations/README.md \
             /usr/share/access-os/wm/migrations/README.md 0644
_aocwm_place %{_datadir}/%{name}/usr/share/access-os/wm/migrations/2026122601-upgrade-legacy-default.sh \
             /usr/share/access-os/wm/migrations/2026122601-upgrade-legacy-default.sh 0755
_aocwm_place %{_datadir}/%{name}/usr/share/access-os/wm/migrations/2026122801-ocean-sound-theme.sh \
             /usr/share/access-os/wm/migrations/2026122801-ocean-sound-theme.sh 0755
_aocwm_place %{_datadir}/%{name}/usr/lib/systemd/system/access-os-shutdown-sound.service \
             /usr/lib/systemd/system/access-os-shutdown-sound.service 0644
_aocwm_place %{_datadir}/%{name}/usr/share/applications/mimeapps.list \
             /usr/share/applications/mimeapps.list 0644
_aocwm_place %{_datadir}/%{name}/usr/share/glib-2.0/schemas/60-access-os-caja.gschema.override \
             /usr/share/glib-2.0/schemas/60-access-os-caja.gschema.override 0644
for _s in hyprland.lua hypridle.conf; do
    _aocwm_place "%{_datadir}/%{name}/usr/share/access-os/wm-hyprland/defaults/hypr/$_s" \
                 "/usr/share/access-os/wm-hyprland/defaults/hypr/$_s" 0644
done
for _s in autostart.lua bindings.lua clipboard.lua input.lua looknfeel.lua monitors.lua; do
    _aocwm_place "%{_datadir}/%{name}/usr/share/access-os/wm-hyprland/defaults/hypr/accessos/$_s" \
                 "/usr/share/access-os/wm-hyprland/defaults/hypr/accessos/$_s" 0644
done
_aocwm_place %{_datadir}/%{name}/usr/share/access-os/wm-hyprland/hotkeys.txt \
             /usr/share/access-os/wm-hyprland/hotkeys.txt 0644
_aocwm_place %{_datadir}/%{name}/usr/share/access-os/wm-hyprland/migrations/README.md \
             /usr/share/access-os/wm-hyprland/migrations/README.md 0644
_aocwm_place %{_datadir}/%{name}/usr/share/access-os/wm-hyprland/migrations/2026122701-fix-panel-bindings.sh \
             /usr/share/access-os/wm-hyprland/migrations/2026122701-fix-panel-bindings.sh 0755
_aocwm_place %{_datadir}/%{name}/usr/share/access-os/wm-hyprland/migrations/2026122801-ocean-sound-theme.sh \
             /usr/share/access-os/wm-hyprland/migrations/2026122801-ocean-sound-theme.sh 0755
_aocwm_place "%{_datadir}/%{name}/usr/bin/access-os-hyprland-session" \
             "/usr/bin/access-os-hyprland-session" 0755
_aocwm_place "%{_datadir}/%{name}/usr/libexec/access-os-hyprland-seed" \
             "/usr/libexec/access-os-hyprland-seed" 0755
_aocwm_place %{_datadir}/%{name}/usr/share/access-os/wm/migrations/2026122901-ocean-gsettings-repair.sh \
             /usr/share/access-os/wm/migrations/2026122901-ocean-gsettings-repair.sh 0755
_aocwm_place %{_datadir}/%{name}/usr/share/access-os/wm-hyprland/migrations/2026122901-ocean-gsettings-repair.sh \
             /usr/share/access-os/wm-hyprland/migrations/2026122901-ocean-gsettings-repair.sh 0755
_aocwm_place %{_datadir}/%{name}/usr/share/access-os/wm-hyprland/migrations/2026122902-fix-autostart-login-sound.sh \
             /usr/share/access-os/wm-hyprland/migrations/2026122902-fix-autostart-login-sound.sh 0755
_aocwm_place %{_datadir}/%{name}/usr/share/access-os/wm-hyprland/migrations/2026122903-fix-waytray-relaunch.sh \
             /usr/share/access-os/wm-hyprland/migrations/2026122903-fix-waytray-relaunch.sh 0755
_aocwm_place %{_datadir}/%{name}/usr/libexec/access-os-waytray-supervise \
             /usr/libexec/access-os-waytray-supervise 0755
_aocwm_place %{_datadir}/%{name}/usr/libexec/access-os-hypr-access-load \
             /usr/libexec/access-os-hypr-access-load 0755
_aocwm_place %{_datadir}/%{name}/usr/share/access-os/wm-hyprland/migrations/2026123001-hypr-access-autostart.sh \
             /usr/share/access-os/wm-hyprland/migrations/2026123001-hypr-access-autostart.sh 0755
glib-compile-schemas /usr/share/glib-2.0/schemas 2>/dev/null || :
mkdir -p /etc/systemd/system/multi-user.target.wants || :
_aocwm_link=/etc/systemd/system/multi-user.target.wants/access-os-shutdown-sound.service
rm -f "$_aocwm_link" 2>/dev/null || :
ln -s /usr/lib/systemd/system/access-os-shutdown-sound.service \
      "$_aocwm_link" 2>/dev/null || :
systemctl daemon-reload || :
exit 0

%postun
if [ $1 -eq 0 ]; then
    _aocwm_state=%{_datadir}/%{name}/placed.sha256
    # _aocwm_prev DST -- hash recorded for DST at placement time.
    _aocwm_prev() {
        if [ -f "$_aocwm_state" ]; then
            awk -v p="$1" '$2 == p { h = $1 } END { print h }' \
                "$_aocwm_state" 2>/dev/null
        fi
        return 0
    }
    # _aocwm_unplace DST -- remove a placed configuration only if
    # it is still exactly what we placed; restore its backup.
    # An administrator-modified destination (and its backup and
    # -new side file) is left in place.
    _aocwm_unplace() {
        _dst="$1"
        _prevhash=$(_aocwm_prev "$_dst")
        _curhash=""
        if [ -f "$_dst" ] && [ ! -L "$_dst" ]; then
            _curhash=$(sha256sum "$_dst" 2>/dev/null | awk '{print $1}')
        fi
        if [ -n "$_prevhash" ] && [ -n "$_curhash" ] \
           && [ "$_curhash" = "$_prevhash" ]; then
            rm -f "$_dst" || :
            rm -f "$_dst.access-os-config-wm-new" || :
            if [ -e "$_dst.access-os-config-wm-backup" ] \
               || [ -L "$_dst.access-os-config-wm-backup" ]; then
                mv -f "$_dst.access-os-config-wm-backup" "$_dst" || :
            fi
        elif [ ! -e "$_dst" ] && [ ! -L "$_dst" ]; then
            rm -f "$_dst.access-os-config-wm-new" || :
        fi
        return 0
    }
    _aocwm_unplace /etc/greetd/config.toml
    _aocwm_unplace /etc/greetd/waygreet.toml
    _aocwm_unplace /etc/skel/.config/miracle-wm/config.yaml
    _aocwm_unplace /etc/skel/.config/hypr/hyprland.lua
    _aocwm_unplace /etc/skel/.config/hypr/hypridle.conf
    _aocwm_unplace /etc/skel/.config/hypr/accessos/autostart.lua
    _aocwm_unplace /etc/skel/.config/hypr/accessos/bindings.lua
    _aocwm_unplace /etc/skel/.config/hypr/accessos/clipboard.lua
    _aocwm_unplace /etc/skel/.config/hypr/accessos/input.lua
    _aocwm_unplace /etc/skel/.config/hypr/accessos/looknfeel.lua
    _aocwm_unplace /etc/skel/.config/hypr/accessos/monitors.lua
    rm -f /etc/systemd/system/multi-user.target.wants/access-os-shutdown-sound.service || :
    rm -f /usr/lib/systemd/system/access-os-shutdown-sound.service || :
    rm -f /usr/libexec/access-os-sound-play \
          /usr/libexec/access-os-greeter-session \
          /usr/libexec/access-os-logoff \
          /usr/libexec/access-os-hotkeys \
          /usr/libexec/access-os-wm-migrate || :
    rm -f /usr/bin/access-os || :
    rm -f /usr/share/access-os/wm/README.md \
          /usr/share/access-os/wm/hotkeys.txt \
          /usr/share/access-os/wm/defaults/miracle-wm/config.yaml \
          /usr/share/access-os/wm/migrations/README.md \
          /usr/share/access-os/wm/migrations/2026122601-upgrade-legacy-default.sh \
          /usr/share/access-os/wm/migrations/2026122801-ocean-sound-theme.sh || :
    rm -f /usr/share/sounds/access-os/system-boot.oga \
          /usr/share/sounds/access-os/login.wav \
          /usr/share/sounds/access-os/system-shutdown.oga \
          /usr/share/sounds/access-os/README.md || :
    rm -f /usr/share/applications/mimeapps.list || :
    rm -f /usr/share/glib-2.0/schemas/60-access-os-caja.gschema.override || :
    rm -f /usr/bin/access-os-hyprland-session \
          /usr/libexec/access-os-hyprland-seed || :
    rm -f /usr/share/access-os/wm-hyprland/hotkeys.txt \
          /usr/share/access-os/wm-hyprland/migrations/README.md \
          /usr/share/access-os/wm-hyprland/migrations/2026122701-fix-panel-bindings.sh \
          /usr/share/access-os/wm-hyprland/migrations/2026122801-ocean-sound-theme.sh \
          /usr/share/access-os/wm-hyprland/defaults/hypr/hyprland.lua \
          /usr/share/access-os/wm-hyprland/defaults/hypr/hypridle.conf \
          /usr/share/access-os/wm-hyprland/defaults/hypr/accessos/autostart.lua \
          /usr/share/access-os/wm-hyprland/defaults/hypr/accessos/bindings.lua \
          /usr/share/access-os/wm-hyprland/defaults/hypr/accessos/clipboard.lua \
          /usr/share/access-os/wm-hyprland/defaults/hypr/accessos/input.lua \
          /usr/share/access-os/wm-hyprland/defaults/hypr/accessos/looknfeel.lua \
          /usr/share/access-os/wm-hyprland/defaults/hypr/accessos/monitors.lua || :
    glib-compile-schemas /usr/share/glib-2.0/schemas 2>/dev/null || :
    rm -f /usr/share/access-os/wm/migrations/2026122901-ocean-gsettings-repair.sh || :
    rm -f /usr/share/access-os/wm-hyprland/migrations/2026122901-ocean-gsettings-repair.sh || :
    rm -f /usr/share/access-os/wm-hyprland/migrations/2026122902-fix-autostart-login-sound.sh || :
    rm -f /usr/share/access-os/wm-hyprland/migrations/2026122903-fix-waytray-relaunch.sh || :
    rm -f /usr/libexec/access-os-waytray-supervise || :
    rm -f /usr/libexec/access-os-hypr-access-load || :
    rm -f /usr/share/access-os/wm-hyprland/migrations/2026123001-hypr-access-autostart.sh || :
    rm -f "$_aocwm_state" || :
    systemctl daemon-reload || :
fi
exit 0

%files
%license wm/usr/share/sounds/access-os/licenses/login.wav-MIT.txt
%license wm/usr/share/sounds/access-os/licenses/GPL-2.0-only.txt
%doc wm/usr/share/sounds/access-os/licenses/freedesktop-0.8-CREDITS
%doc README.md
%{_datadir}/%{name}/etc/greetd/config.toml
%{_datadir}/%{name}/etc/greetd/waygreet.toml
%{_datadir}/%{name}/etc/skel/.config/miracle-wm/config.yaml
%{_datadir}/%{name}/usr/share/sounds/access-os/system-boot.oga
%{_datadir}/%{name}/usr/share/sounds/access-os/login.wav
%{_datadir}/%{name}/usr/share/sounds/access-os/system-shutdown.oga
%{_datadir}/%{name}/usr/share/sounds/access-os/README.md
%{_datadir}/%{name}/usr/libexec/access-os-sound-play
%{_datadir}/%{name}/usr/libexec/access-os-greeter-session
%{_datadir}/%{name}/usr/libexec/access-os-logoff
%{_datadir}/%{name}/usr/libexec/access-os-hotkeys
%{_datadir}/%{name}/usr/libexec/access-os-wm-migrate
%{_datadir}/%{name}/usr/bin/access-os
%{_datadir}/%{name}/usr/share/access-os/wm/README.md
%{_datadir}/%{name}/usr/share/access-os/wm/hotkeys.txt
%{_datadir}/%{name}/usr/share/access-os/wm/defaults/miracle-wm/config.yaml
%{_datadir}/%{name}/usr/share/access-os/wm/migrations/README.md
%{_datadir}/%{name}/usr/share/access-os/wm/migrations/2026122601-upgrade-legacy-default.sh
%{_datadir}/%{name}/usr/share/access-os/wm/migrations/2026122801-ocean-sound-theme.sh
%{_datadir}/%{name}/usr/lib/systemd/system/access-os-shutdown-sound.service
%{_presetdir}/99-access-os.preset
%{_datadir}/%{name}/usr/share/applications/mimeapps.list
%{_datadir}/%{name}/usr/share/glib-2.0/schemas/60-access-os-caja.gschema.override
%{_datadir}/%{name}/etc/skel/.config/hypr/hyprland.lua
%{_datadir}/%{name}/etc/skel/.config/hypr/hypridle.conf
%{_datadir}/%{name}/etc/skel/.config/hypr/accessos/autostart.lua
%{_datadir}/%{name}/etc/skel/.config/hypr/accessos/bindings.lua
%{_datadir}/%{name}/etc/skel/.config/hypr/accessos/clipboard.lua
%{_datadir}/%{name}/etc/skel/.config/hypr/accessos/input.lua
%{_datadir}/%{name}/etc/skel/.config/hypr/accessos/looknfeel.lua
%{_datadir}/%{name}/etc/skel/.config/hypr/accessos/monitors.lua
%{_datadir}/%{name}/usr/share/access-os/wm-hyprland/defaults/hypr/hyprland.lua
%{_datadir}/%{name}/usr/share/access-os/wm-hyprland/defaults/hypr/hypridle.conf
%{_datadir}/%{name}/usr/share/access-os/wm-hyprland/defaults/hypr/accessos/autostart.lua
%{_datadir}/%{name}/usr/share/access-os/wm-hyprland/defaults/hypr/accessos/bindings.lua
%{_datadir}/%{name}/usr/share/access-os/wm-hyprland/defaults/hypr/accessos/clipboard.lua
%{_datadir}/%{name}/usr/share/access-os/wm-hyprland/defaults/hypr/accessos/input.lua
%{_datadir}/%{name}/usr/share/access-os/wm-hyprland/defaults/hypr/accessos/looknfeel.lua
%{_datadir}/%{name}/usr/share/access-os/wm-hyprland/defaults/hypr/accessos/monitors.lua
%{_datadir}/%{name}/usr/share/access-os/wm-hyprland/hotkeys.txt
%{_datadir}/%{name}/usr/share/access-os/wm-hyprland/migrations/README.md
%{_datadir}/%{name}/usr/share/access-os/wm-hyprland/migrations/2026122701-fix-panel-bindings.sh
%{_datadir}/%{name}/usr/share/access-os/wm-hyprland/migrations/2026122801-ocean-sound-theme.sh
%{_datadir}/%{name}/usr/bin/access-os-hyprland-session
%{_datadir}/%{name}/usr/libexec/access-os-hyprland-seed
%{_datadir}/wayland-sessions/accessos-hyprland.desktop

%{_datadir}/%{name}/usr/share/access-os/wm/migrations/2026122901-ocean-gsettings-repair.sh
%{_datadir}/%{name}/usr/share/access-os/wm-hyprland/migrations/2026122901-ocean-gsettings-repair.sh
%{_datadir}/%{name}/usr/share/access-os/wm-hyprland/migrations/2026122902-fix-autostart-login-sound.sh
%{_datadir}/%{name}/usr/share/access-os/wm-hyprland/migrations/2026122903-fix-waytray-relaunch.sh
%{_datadir}/%{name}/usr/libexec/access-os-waytray-supervise

%{_datadir}/%{name}/usr/libexec/access-os-hypr-access-load

%{_datadir}/%{name}/usr/share/access-os/wm-hyprland/migrations/2026123001-hypr-access-autostart.sh

%changelog
* Wed Dec 30 2026 Boo15mario <alek@boo15mario.com> - 0.1.0-13
- Start the packaged hypr-access announcer through idempotent, serialized
  plugin IPC at Hyprland session start (defaults and skeleton).
- Migration 2026123001 preserves custom content, backs up exact old bytes,
  and leaves failed writes pending. GNOME and MiracleWM are unchanged.
- Carry the complete Release12 enumeration forward, and explicitly install,
  place, erase and own the new loader and Hyprland migration.
* Tue Dec 29 2026 Boo15mario <alek@boo15mario.com> - 0.1.0-12
- COPR recipe: enumerate, install, place and erase the supervisor
  and migrations 2026122901 (both trees), 2026122902 and 2026122903
  (Hyprland), from upstream commit 4ad364061e162020d4d5e12c94babbbcdeb5ccc5.
- Hyprland tray client relaunch: the waytray client
  exits when the session locks (its layer surface does
  not survive the lock transition) and nothing in this
  stack relaunched it on unlock, so the tray stayed
  empty for the rest of the session. The autostart now
  runs the client under the new
  /usr/libexec/access-os-waytray-supervise supervisor,
  which relaunches it whenever it exits, waiting out
  any active lock first. hypridle unlock_cmd was
  evaluated and does not fire for waylock unlocks in
  this stack (verified on hypridle 0.1.9). New
  migration 2026122903 carries existing users
  autostart.lua files forward (byte-identical defaults
  replaced, user-modified files get only the bare
  client exec line rewritten). Packaging note: the
  per-file enumeration in the OBS/COPR spec copies
  needs the two new files (the supervisor in
  wm-hyprland/usr/libexec and migration 2026122903),
  the same follow-up the Release 11 migrations needed;
  the git spec carries the release bump and this
  changelog only, as in Release 11.
* Tue Dec 29 2026 Boo15mario <alek@boo15mario.com> - 0.1.0-11
- Ocean migration honesty: new migration 2026122901 in
  both trees redoes the GSettings half of 2026122801.
  That migration's exit status only reflected its
  settings.ini half, so a failed gsettings set (for
  example where the org.gnome.desktop schemas are not
  reachable in the session) was still recorded done and
  theme-name stayed "freedesktop". 2026122901 verifies
  by read-back and exits non-zero when it cannot
  complete, so it stays pending and retries instead.
- Hyprland autostart sound fix: the shipped autostart
  no longer starts waysounds, which speaks only
  MiracleWM's i3-IPC socket and exited immediately on
  every Hyprland login. The login sound is now the
  access-os-sound-play one-shot the MiracleWM startup
  list carries. New migration 2026122902 carries
  existing users' autostart.lua files forward
  (byte-identical defaults replaced, user-modified
  files get only the waysounds exec line rewritten).
* Mon Dec 28 2026 Boo15mario <alek@boo15mario.com> - 0.1.0-10
- Ocean sound theme for the WM edition: new migration
  2026122801 in both trees (MiracleWM and Hyprland)
  selects KDE's Ocean theme -- org.gnome.desktop.sound
  theme-name plus gtk-sound-theme-name in the GTK 3
  and GTK 4 settings.ini -- for GTK event sounds,
  replacing the freedesktop default. A theme the user
  chose is left alone and logged. The theme files
  come from the distro ocean-sound-theme package,
  added to the WM images with this release; the
  session sounds (boot/login/shutdown/logoff) are
  unchanged.
* Sun Dec 27 2026 Boo15mario <alek@boo15mario.com> - 0.1.0-9
- Hyprland panel keys fixed: Super+Ctrl+V now runs wayclip
  and Super+Ctrl+N runs waynotify-client. Releases 7-8
  bound wayclip-panel / waynotify-panel, which exist in
  no shipped package (wayclip ships wayclip and
  wayclip-daemon; waynotify ships waynotify and
  waynotify-client), so both keys were dead.
- access-os CLI generalised across the two WM trees:
  hotkeys shows the running session's tree (the Hyprland
  hotkeys.txt under Hyprland, the MiracleWM one under
  MiracleWM; ACCESS_OS_WM overrides), and config migrate
  runs the migration machinery for that tree (optional
  hyprland|miraclewm argument). access-os-wm-migrate
  takes the tree as an argument (no argument keeps the
  MiracleWM behaviour its startup entry relies on), and
  access-os-hotkeys reads the file the CLI passes it.
- First Hyprland migration, 2026122701: seeds any missing
  config files and carries existing bindings.lua files
  forward -- an unmodified pre-Release-9 default is
  replaced with a .bak kept; a user-modified file gets
  only the two dead command names rewritten, also with
  a .bak. The Hyprland seed helper now runs pending
  migrations at session start.
* Sun Dec 27 2026 Boo15mario <alek@boo15mario.com> - 0.1.0-8
- Hyprland autostart: start waytray-daemon and wayclip-daemon
  before their clients. Neither daemon is activatable (their
  packages ship no D-Bus service or systemd unit files), so a
  client started alone failed: waytray's client showed a
  "Failed to get items: ... ServiceUnknown" banner and
  wayclip's client never saw its daemon socket.
- access-os config restore now restores the Hyprland
  configuration from /usr/share/access-os/wm-hyprland/
  defaults/hypr, keeping replaced files as
  <name>.bak.<timestamp>; help text updated from the
  MiracleWM wording.
* Sat Dec 26 2026 Boo15mario <alek@boo15mario.com> - 0.1.0-7
- Hyprland edition configuration (the compositor switch,
  2026-12-26): the wm-hyprland tree ships the Access OS
  Hyprland defaults (hyprland.lua and its accessos modules,
  plus hypridle.conf) as the seed and restore source under
  /usr/share/access-os/wm-hyprland, placed into
  /etc/skel/.config/hypr with the same hash-tracked,
  administrator-preserving placement as the other
  configuration files; the access-os-hyprland-session
  launcher and access-os-hyprland-seed helper; and the
  greetd session entry
  /usr/share/wayland-sessions/accessos-hyprland.desktop.
  The MiracleWM configuration is unchanged and still ships.
  Also adds BuildRequires: systemd-rpm-macros -- %{_presetdir}
  (used since Release 4, never before built in COPR) does not
  expand in the COPR mock buildroot without it.
* Sat Dec 26 2026 Boo15mario <alek@boo15mario.com> - 0.1.0-6
- Caja is the WM edition's default file manager (Stage E
  decision): a system mimeapps.list defaults inode/directory
  and application/x-mate-saved-search to caja-folder-handler,
  and a GSettings override keeps Caja from drawing desktop
  icons in the WM session (it is the file manager, never the
  desktop handler). No keybinding yet: the edition is moving
  to a shared Hyprland configuration and the file-manager
  binding lands there.
* Sat Dec 26 2026 Boo15mario <alek@boo15mario.com> - 0.1.0-5
- MiracleWM keybinding planes in the shipped default (Super:
  system, Super+Shift: applications, Super+Ctrl: panels,
  Super+Ctrl+Alt: notices and toggles); Super+K opens a GTK
  hotkey reference list a screen reader can read. Existing
  keys are never moved or shadowed (the process viewer is
  on Super+Shift+M because Super+Shift+P is MiracleWM's
  pin-to-workspace toggle).
- access-os command: hotkeys, lock, toggle (do-not-disturb,
  stay-awake, night-light), notice (time, date, battery) and
  config restore / migrate subcommands; hotkeys call the
  same commands.
- Configuration discipline under /usr/share/access-os/wm:
  package-owned defaults, restore with timestamped .bak
  backups, and an update-migrations mechanism; migration
  2026122601 upgrades installs still on the unmodified
  legacy default and leaves user-modified configs alone.
- MiracleWM magnifier section documented in the default
  config, shipped disabled (Super+Esc toggles the lens).
* Wed Dec 23 2026 Boo15mario <alek@boo15mario.com> - 0.1.0-4
- Ship /usr/lib/systemd/system-preset/99-access-os.preset
  enabling greetd.service, access-os-shutdown-sound.service
  and waydroid-container.service, so systemd's first-boot
  preset policy no longer deletes the login stack's
  enablement (first WM ISO smoke test, 2026-12-23: the
  preset application removed the hand-made wants symlinks
  and greetd never started at boot). Correct the greetd
  configuration note: the live image no longer appends a
  root [initial_session] block either -- it pre-empted the
  greeter in the same smoke test -- and its config.sh now
  writes this same configuration.
* Fri Dec 18 2026 Alek Don Balaberda <alek@boo15mario.com> - 0.1.0-3
- Fix Hermes review findings. Remove the [initial_session]
  root/sleep-infinity block from the packaged greetd config (it
  pre-empted the greeter on installed systems; the live image
  adds its own initial session via its config.sh). Add
  Conflicts=shutdown.target to the shutdown-sound unit so its
  ExecStop is actually scheduled at shutdown. Scope
  access-os-logoff to the current logind session (miraclemsg
  exit, then loginctl terminate-session for $XDG_SESSION_ID,
  then only that session's leader PID) and drop the
  process-name-wide pkill fallback that could kill the same
  user's other sessions. Harden the scriptlets: atomic
  temp-file-plus-rename placement with explicit root:root
  ownership and modes, sha256 tracking of placed configurations
  in placed.sha256 (with the Release 2 canonical hashes as a
  legacy fallback), administrator-modified configurations are
  backed up and preserved with the new version placed at a
  .access-os-config-wm-new side file instead of overwritten,
  and erase removes only unmodified placed configurations,
  restoring their backups.
* Fri Dec 18 2026 Alek Don Balaberda <alek@boo15mario.com> - 0.1.0-2
- Add the session sounds (boot, login, shutdown, log off): the
  sound files under usr/share/sounds/access-os (login.wav from the
  repository's etc/access-os/sounds; system-boot.oga and
  system-shutdown.oga are placeholders from the freedesktop sound
  theme, service-login and service-logout), the
  access-os-sound-play helper, the access-os-greeter-session
  wrapper that plays the boot sound at the greeter, the
  access-os-logoff action (Super+Shift+E; plays the shutdown
  sound, then ends the session) and the
  access-os-shutdown-sound systemd service. The greetd
  configuration now starts the greeter through the wrapper, and
  the MiracleWM configuration plays the login sound at session
  start and binds the log-off action.
* Fri Dec 18 2026 Alek Don Balaberda <alek@boo15mario.com> - 0.1.0-1
- Initial package of the Access OS WM edition configuration
  (access-os-config wm/ subtree at 576fbd9e): greetd and waygreet
  configuration and the default MiracleWM session configuration.
  The files are placed at their /etc system paths by the
  post-install scriptlet (with backup/restore on erase) because
  /etc/greetd/config.toml is owned by the greetd package and
  cannot be owned by two packages at once.
