#!/usr/bin/python3
"""Release13 isolated tests. Never connect to a real compositor/session bus."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

SRC = Path(os.environ.get('ACCESS_OS_WM_SOURCE', '.')).resolve()
REL = SRC / 'release10' if (SRC / 'release10').exists() else SRC
ROOT = Path(os.environ.get('ACCESS_OS_BUILDROOT', REL / 'wm-hyprland'))
MIG = '2026123001-hypr-access-autostart.sh'
CALL = b'    hl.exec_cmd("/usr/libexec/access-os-hypr-access-load")\n'
ANCHOR = b'    hl.exec_cmd("/usr/libexec/access-os-hyprland-seed")\n'

class Release13(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.home = self.base / 'home'
        self.home.mkdir()
        self.bin = self.base / 'bin'
        self.bin.mkdir()
        self.runtime = self.base / 'runtime'
        self.runtime.mkdir()
        self.env = dict(os.environ, HOME=str(self.home), XDG_CONFIG_HOME=str(self.home/'cfg'), XDG_STATE_HOME=str(self.home/'state'), XDG_RUNTIME_DIR=str(self.runtime), HYPRLAND_INSTANCE_SIGNATURE='test_instance', PATH=str(self.bin)+':'+os.environ['PATH'], MOCK=str(self.base/'mock'), FAIL='')
        self.dest = self.home / 'cfg/hypr/accessos/autostart.lua'
        self.migration = ROOT / 'usr/share/access-os/wm-hyprland/migrations' / MIG
        self.loader = self.base / 'loader'
        text = (ROOT/'usr/libexec/access-os-hypr-access-load').read_text()
        self.plugin = self.base / 'plugin.so'
        self.plugin.touch()
        self.loader.write_text(text.replace('/usr/lib64/hypr-access/hypr-access-announcer.so', str(self.plugin)))
        mock = self.bin/'hyprctl'
        mock.write_text('''#!/usr/bin/python3
import json, os, sys, time
from pathlib import Path
p = Path(os.environ['MOCK'])
a = sys.argv[1:]
with open(str(p)+'.log', 'a') as log: log.write(json.dumps(a)+'\\n')
fail = os.environ['FAIL']
if fail == 'ipc': sys.exit(1)
if a == ['-j', 'plugin', 'list']:
    if fail == 'json': print('not json')
    elif fail == 'schema': print('{}')
    else: print(p.read_text() if p.exists() else '[]')
elif a[:2] == ['plugin', 'load']:
    if fail == 'load': sys.exit(1)
    time.sleep(0.05)
    if fail != 'verify': p.write_text('[{"name":"hypr-access-announcer"}]')
    print('ok')
else: sys.exit(99)
''')
        mock.chmod(0o755)

    def run_mig(self, rc=0):
        p = subprocess.run(['bash', str(self.migration)], env=self.env, capture_output=True)
        self.assertEqual(p.returncode, rc, p.stdout+p.stderr)
        return p

    def load(self, rc=0):
        p = subprocess.run(['python3', str(self.loader)], env=self.env, capture_output=True, timeout=15)
        self.assertEqual(p.returncode, rc, p.stdout+p.stderr)

    def test_payload_and_defaults(self):
        for rel in ['usr/libexec/access-os-hypr-access-load', 'usr/share/access-os/wm-hyprland/migrations/'+MIG]:
            p = ROOT/rel
            self.assertEqual(p.read_bytes(), (REL/'wm-hyprland'/rel).read_bytes())
            self.assertEqual(p.stat().st_mode & 0o777, 0o755)
        for rel in ['etc/skel/.config/hypr/accessos/autostart.lua', 'usr/share/access-os/wm-hyprland/defaults/hypr/accessos/autostart.lua']:
            self.assertEqual((REL/'wm-hyprland'/rel).read_bytes().count(CALL), 1)
        self.assertFalse(any('hypr' in str(p).lower() for p in (REL/'wm').rglob('*')))
        subprocess.run(['bash','-n',str(self.migration)],check=True)
        compile(self.loader.read_text(),str(self.loader),'exec')

    def test_duplicate_and_compositor_restart(self):
        self.load(); self.load()
        log = Path(self.env['MOCK']+'.log')
        calls = [json.loads(l) for l in log.read_text().splitlines()]
        self.assertEqual(sum(c[:2] == ['plugin','load'] for c in calls),1)
        Path(self.env['MOCK']).unlink()
        self.load()
        calls = [json.loads(l) for l in log.read_text().splitlines()]
        self.assertEqual(sum(c[:2] == ['plugin','load'] for c in calls),2)

    def test_concurrent_duplicate(self):
        ps = [subprocess.Popen(['python3',str(self.loader)],env=self.env,stdout=subprocess.PIPE,stderr=subprocess.PIPE) for _ in range(4)]
        for p in ps:
            out,err=p.communicate(timeout=15)
            self.assertEqual(p.returncode,0,out+err)
        calls=[json.loads(l) for l in Path(self.env['MOCK']+'.log').read_text().splitlines()]
        self.assertEqual(sum(c[:2] == ['plugin','load'] for c in calls),1)

    def test_loader_failures_and_retry(self):
        for failure in ['ipc','json','schema','load','verify']:
            self.env['FAIL']=failure
            self.load(1)
            self.assertFalse(Path(self.env['MOCK']).exists())
        self.env['FAIL']=''
        self.load()

    def test_missing_session_and_plugin(self):
        self.plugin.unlink(); self.load(1)
        self.env.pop('HYPRLAND_INSTANCE_SIGNATURE'); self.load(1)

    def test_migration_empty_and_unset_xdg_fallback(self):
        dest = self.home / '.config/hypr/accessos/autostart.lua'
        dest.parent.mkdir(parents=True)
        for value in ['', None]:
            dest.write_bytes(ANCHOR)
            if value is None:
                self.env.pop('XDG_CONFIG_HOME', None)
            else:
                self.env['XDG_CONFIG_HOME'] = value
            self.run_mig()
            self.assertEqual(dest.read_bytes(), ANCHOR + CALL)

    def test_migration_missing_and_custom_no_anchor(self):
        self.run_mig()
        self.assertFalse(self.dest.exists())
        self.dest.parent.mkdir(parents=True)
        self.dest.write_bytes(b'-- personal configuration\n')
        self.run_mig()
        self.assertEqual(self.dest.read_bytes(),b'-- personal configuration\n')
        self.assertEqual(len(list(self.dest.parent.iterdir())),1)

    def test_migration_pristine_modified_backup_idempotence(self):
        self.dest.parent.mkdir(parents=True)
        for old in [ANCHOR, b'-- user settings before\n'+ANCHOR+b'-- user settings after\n']:
            self.dest.write_bytes(old)
            self.dest.chmod(0o640)
            self.run_mig()
            self.assertEqual(self.dest.read_bytes(), old.replace(ANCHOR,ANCHOR+CALL))
            self.assertEqual(self.dest.stat().st_mode & 0o777,0o640)
            backups=list(self.dest.parent.glob('*.bak.*'))
            self.assertTrue(any(p.read_bytes()==old for p in backups))
            snapshot={p.name:p.read_bytes() for p in self.dest.parent.iterdir()}
            self.run_mig()
            self.assertEqual(snapshot,{p.name:p.read_bytes() for p in self.dest.parent.iterdir()})

    def test_migration_failure_and_runner_done_semantics(self):
        self.dest.parent.mkdir(parents=True)
        real = self.base/'real.lua'; real.write_bytes(ANCHOR)
        self.dest.symlink_to(real)
        self.run_mig(1)
        migrations = self.base/'migrations'; migrations.mkdir()
        shutil.copy2(self.migration,migrations/MIG)
        runner = self.base/'runner'
        text = (REL/'wm/usr/libexec/access-os-wm-migrate').read_text()
        runner.write_text(text.replace('/usr/share/access-os/wm-hyprland/migrations',str(migrations)))
        subprocess.run(['bash',str(runner),'hyprland'],env=self.env,check=True)
        done = self.home/'state/access-os/wm-hyprland/migrations.done'
        self.assertEqual(done.read_bytes(),b'')
        self.assertEqual(real.read_bytes(),ANCHOR)
        self.dest.unlink(); self.dest.write_bytes(ANCHOR)
        subprocess.run(['bash',str(runner),'hyprland'],env=self.env,check=True)
        self.assertEqual(done.read_text(),MIG+'\n')
        snapshot={p.name:p.read_bytes() for p in self.dest.parent.iterdir()}
        subprocess.run(['bash',str(runner),'hyprland'],env=self.env,check=True)
        self.assertEqual(snapshot,{p.name:p.read_bytes() for p in self.dest.parent.iterdir()})
        self.assertEqual(done.read_text(),MIG+'\n')

    def test_backup_and_write_failure_preserve_original(self):
        self.dest.parent.mkdir(parents=True)
        self.dest.write_bytes(ANCHOR)
        code = self.migration.read_text().split("python3 - <<'PY'\n",1)[1].rsplit('\nPY',1)[0]
        for expression in ["mock.patch('shutil.copy2', side_effect=OSError('backup failure'))", "mock.patch('os.replace', side_effect=OSError('write failure'))"]:
            wrapper = 'from unittest import mock\nwith '+expression+':\n    exec('+repr(code)+')\n'
            p=subprocess.run(['python3','-c',wrapper],env=self.env,capture_output=True)
            self.assertNotEqual(p.returncode,0)
            self.assertEqual(self.dest.read_bytes(),ANCHOR)

if __name__ == '__main__': unittest.main(verbosity=2)
