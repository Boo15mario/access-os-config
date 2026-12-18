# Access OS session sounds

These files are installed to `/usr/share/sounds/access-os/` by the
access-os-config-wm package and played by
`/usr/libexec/access-os-sound-play`:

| File                 | Played when                                   | Source |
|----------------------|-----------------------------------------------|--------|
| `system-boot.oga`    | the system boots to the greeter (login screen) | placeholder: the freedesktop sound theme's `service-login.oga` (sound-theme-freedesktop 0.8) |
| `login.wav`          | a user session starts (MiracleWM startup)      | Alek's own sound, from this repository's `etc/access-os/sounds/login.wav` (the Arch/Niri-era tree) |
| `system-shutdown.oga` | the system shuts down, and again on log off   | placeholder: the freedesktop sound theme's `service-logout.oga` (sound-theme-freedesktop 0.8) |

The shutdown and log-off events deliberately share one sound, as
requested when this was set up (2026-12-18).

## Using your own sounds

Replace any file here with your own recording, keeping the same
file name; nothing else needs to change. The boot and shutdown
sounds are placeholders in a standard format (Ogg Vorbis) — drop a
replacement `.oga`/`.ogg` in under the same name. `login.wav` is a
44.1 kHz stereo WAV, about 11 seconds; a replacement should
probably be shorter.

If a file is missing from this directory, the player falls back to
the matching freedesktop sound-theme file
(`/usr/share/sounds/freedesktop/stereo/service-login.oga` or
`service-logout.oga`) so the events still make a sound.
