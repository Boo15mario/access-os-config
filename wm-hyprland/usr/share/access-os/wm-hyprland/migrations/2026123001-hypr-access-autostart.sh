#!/bin/bash
# Release 13: add the packaged announcer to the existing Lua session-start
# callback. Preserve user edits; insert only after the exact shipped seed
# command. Custom configurations without that anchor are deliberately left
# alone, as in earlier migrations. Missing files are installed by the seed.
# Backup/write/verification errors exit nonzero so the runner leaves us pending.
set -u
python3 - <<'PY'
import os
from pathlib import Path
import shutil
import tempfile

path = Path(os.environ.get('XDG_CONFIG_HOME') or str(Path.home() / '.config')) / 'hypr/accessos/autostart.lua'
anchor = b'    hl.exec_cmd("/usr/libexec/access-os-hyprland-seed")\n'
line = b'    hl.exec_cmd("/usr/libexec/access-os-hypr-access-load")\n'
if path.is_symlink():
    raise SystemExit('2026123001: refusing symlink autostart.lua; left pending')
if not path.exists():
    print('2026123001: missing autostart.lua; seed supplies the default')
    raise SystemExit(0)
old = path.read_bytes()
if line in old.splitlines(keepends=True):
    print('2026123001: announcer autostart already present')
    raise SystemExit(0)
if old.splitlines(keepends=True).count(anchor) != 1:
    print('2026123001: custom autostart without one exact seed anchor; left untouched')
    raise SystemExit(0)
new = old.replace(anchor, anchor + line, 1)
# Unique backup avoids overwriting an earlier migration's same-second backup.
fd, backup = tempfile.mkstemp(prefix=path.name + '.bak.', dir=path.parent)
os.close(fd)
shutil.copy2(path, backup)
if Path(backup).read_bytes() != old:
    raise SystemExit('2026123001: backup verification failed; left pending')
fd, target = tempfile.mkstemp(prefix=path.name + '.new.', dir=path.parent)
try:
    with os.fdopen(fd, 'wb') as stream:
        stream.write(new)
        stream.flush()
        os.fsync(stream.fileno())
    shutil.copymode(path, target)
    os.replace(target, path)
finally:
    if os.path.exists(target):
        os.unlink(target)
if path.read_bytes() != new:
    raise SystemExit('2026123001: installed bytes verification failed; left pending')
print('2026123001: added announcer after seed; old bytes kept in ' + backup)
PY
