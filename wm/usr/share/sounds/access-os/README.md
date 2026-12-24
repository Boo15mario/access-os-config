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

## Per-file licensing and provenance

### login.wav

`login.wav` is Alek's own recording. Rights holder: Alek (GitHub identity
Boo15mario). Licensed under the MIT License; grant confirmed December 23,
2026: "login.wav is my own recording — license it MIT and have Sarah finish
the evidence." The full license is in `licenses/login.wav-MIT.txt`, also
installed as RPM license documentation.

SHA-256: `b1bf7154c7031f21c3375dfd73828d3c1afb0c5387d90fdfe4c08445232ac456`.

### system-boot.oga and system-shutdown.oga — release verification pending

Reported provenance is sound-theme-freedesktop 0.8:

- `system-boot.oga`: renamed `stereo/service-login.oga`;
  SHA-256 `16dfca166af2c8e0729b32eeaf032b9056aa9c590adbb4a69cfacae915bbf1cc`.
- `system-shutdown.oga`: renamed `stereo/service-logout.oga`;
  SHA-256 `eda93bd99f6e2a775616ed69bcd23d9e796631aa1485d7fa50b79be669171181`.

The upstream 0.8 Git tag's CREDITS states exactly:

    service-login
    service-logout
            Copyright: The Pidgin developers
            License: GPLv2

Source: https://cgit.freedesktop.org/sound-theme-freedesktop/plain/CREDITS?h=0.8
Tag 0.8 points to commit `9d2ac65a2f88263f0eec8b777ef3bdc023b93c25`.
The complete text is preserved in `licenses/freedesktop-0.8-CREDITS`.
This is upstream Git-tag evidence, NOT evidence extracted from the actual
0.8 release tarball. A byte comparison against the release's two audio files
has not been completed. No re-encoding or byte-identical claim is established.
Do not apply the repository/configuration MIT declaration to these recordings.

Publication remains blocked until an authorized local/library copy of the
upstream 0.8 tarball is inspected, its relevant notices are preserved, and
its exact files are compared with these copies. If the attribution is tied
successfully, upstream's `GPLv2` (not `GPLv2+`) calls for GPL-2.0-only, the GPL
version 2 text, and an aggregate RPM License expression including that license.
No other theme assets' CC or GPLv2+ licenses are inferred for these two files.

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
