Name:           access-os-config-wm
Version:        0.1.0
Release:        2%{?dist}
Summary:        Access OS WM edition session configuration (greetd, MiracleWM defaults)

License:        MIT
URL:            https://github.com/Boo15mario/access-os-config
Source0:        %{name}-%{version}.tar.gz

BuildArch:      noarch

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
The scriptlet backs up a differing pre-existing file to
<path>.access-os-config-wm-backup before replacing it, and the
erase scriptlet restores that backup (or removes the placed file)
when the package is erased, so installing and removing this
package leaves the greetd configuration as it was found.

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
    %{buildroot}%{_datadir}/%{name}/usr/libexec/
install -d %{buildroot}%{_datadir}/%{name}/usr/lib/systemd/system
install -p -m 0644 wm/usr/lib/systemd/system/access-os-shutdown-sound.service \
    %{buildroot}%{_datadir}/%{name}/usr/lib/systemd/system/

%post
for f in greetd/config.toml greetd/waygreet.toml; do
    src=%{_datadir}/%{name}/etc/$f
    dst=/etc/$f
    mkdir -p "$(dirname "$dst")"
    if [ -e "$dst" ] && ! cmp -s "$src" "$dst" \
       && [ ! -e "$dst.access-os-config-wm-backup" ]; then
        cp -a "$dst" "$dst.access-os-config-wm-backup" || :
    fi
    cp -f "$src" "$dst" || :
done
mkdir -p /etc/skel/.config/miracle-wm
cp -f %{_datadir}/%{name}/etc/skel/.config/miracle-wm/config.yaml \
      /etc/skel/.config/miracle-wm/config.yaml || :
mkdir -p /usr/share/sounds/access-os
cp -f %{_datadir}/%{name}/usr/share/sounds/access-os/system-boot.oga \
      %{_datadir}/%{name}/usr/share/sounds/access-os/login.wav \
      %{_datadir}/%{name}/usr/share/sounds/access-os/system-shutdown.oga \
      %{_datadir}/%{name}/usr/share/sounds/access-os/README.md \
      /usr/share/sounds/access-os/ || :
mkdir -p /usr/libexec
cp -f %{_datadir}/%{name}/usr/libexec/access-os-sound-play \
      %{_datadir}/%{name}/usr/libexec/access-os-greeter-session \
      %{_datadir}/%{name}/usr/libexec/access-os-logoff \
      /usr/libexec/ || :
chmod 755 /usr/libexec/access-os-sound-play \
          /usr/libexec/access-os-greeter-session \
          /usr/libexec/access-os-logoff || :
mkdir -p /usr/lib/systemd/system
cp -f %{_datadir}/%{name}/usr/lib/systemd/system/access-os-shutdown-sound.service \
      /usr/lib/systemd/system/ || :
mkdir -p /etc/systemd/system/multi-user.target.wants
ln -sf /usr/lib/systemd/system/access-os-shutdown-sound.service \
       /etc/systemd/system/multi-user.target.wants/access-os-shutdown-sound.service || :
systemctl daemon-reload || :

%postun
if [ $1 -eq 0 ]; then
    for f in greetd/config.toml greetd/waygreet.toml; do
        dst=/etc/$f
        if [ -e "$dst.access-os-config-wm-backup" ]; then
            mv -f "$dst.access-os-config-wm-backup" "$dst" || :
        else
            rm -f "$dst" || :
        fi
    done
    rm -f /etc/skel/.config/miracle-wm/config.yaml || :
    rm -f /etc/systemd/system/multi-user.target.wants/access-os-shutdown-sound.service || :
    rm -f /usr/lib/systemd/system/access-os-shutdown-sound.service || :
    rm -f /usr/libexec/access-os-sound-play \
          /usr/libexec/access-os-greeter-session \
          /usr/libexec/access-os-logoff || :
    rm -f /usr/share/sounds/access-os/system-boot.oga \
          /usr/share/sounds/access-os/login.wav \
          /usr/share/sounds/access-os/system-shutdown.oga \
          /usr/share/sounds/access-os/README.md || :
    systemctl daemon-reload || :
fi

%files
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
%{_datadir}/%{name}/usr/lib/systemd/system/access-os-shutdown-sound.service

%changelog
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
