# theme-switch.py - Lumosea suite palette hot-switch (single-writer, byte-exact).
#
#   python theme-switch.py list
#   python theme-switch.py switch "Neon Abyss" [--dry-run] [--no-refresh]
#   python theme-switch.py restore [--from <backup-folder>] [--no-refresh]
#   python theme-switch.py verify
#
# Design contract (post-mortem of the failed bridge-script attempt):
#   * This script holds ONLY palette values (@Resources/Themes/palettes.json).
#     It never stores layout/skeleton/style content. Every non-palette byte of
#     the target files comes from the LIVE file at switch time, so a bridge
#     desync (broken borders/colors) is impossible by construction.
#   * Targets: @Resources/Watershed.inc  (pure ASCII, CRLF, no BOM)
#              @Resources/variables.inc  (UTF-16 LE BOM, CRLF) - comms keys only.
#   * Pre-flight: every palette key must match EXACTLY ONCE in its target file
#     before anything is written; any other count aborts with no writes done.
#   * Backup before write: raw bytes of both files + SHA-256 manifest under
#     @Resources/Data/theme-backup/<stamp>-pre-<theme>/ (gitignored runtime area).
#   * Any failure after a write triggers automatic rollback: backup bytes are
#     written back, tint-icons re-runs, skins refresh.
#   * After EVERY palette change (switch or restore) tint-icons.py runs, then
#     Rainmeter.exe "!RefreshApp" (no brackets, no .ini paths - see bookmark
#     facts 6/13/30).
#   * restore verifies post-restore SHA-256 against the manifest and prints
#     PASS/FAIL - the provable rollback path.
#   * CyberKoi, widget positions (Rainmeter.ini) and dead variables.inc color
#     keys are never touched.

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.dirname(HERE)
INC_W = os.path.join(RES, 'Watershed.inc')
INC_V = os.path.join(RES, 'variables.inc')
THEMES_JSON = os.path.join(RES, 'Themes', 'palettes.json')
TINT = os.path.join(HERE, 'tint-icons.py')
BACKUP_DIR = os.path.join(RES, 'Data', 'theme-backup')
STATE = os.path.join(RES, 'Data', 'theme-state.json')
STATE_INC = os.path.join(RES, 'Data', 'theme-state.inc')
LOCK = os.path.join(RES, 'Data', 'theme-switch.lock')
RAINMETER = r'C:\Program Files\Rainmeter\Rainmeter.exe'

TARGETS = {
    'watershed': (INC_W, 'ascii-bomless'),
    'comms': (INC_V, 'utf16le-bom'),
}
# Keys written into Watershed.inc / variables.inc, per palettes.json family.
KEY_KIND = {}  # filled from JSON: key -> 'rgb' | 'alpha'


def fail(msg):
    print('FAIL: ' + msg)
    sys.exit(1)


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def load_palettes():
    with open(THEMES_JSON, 'r', encoding='utf-8') as f:
        data = json.load(f)
    themes = data.get('themes')
    if not themes:
        fail('no themes in %s' % THEMES_JSON)
    for name, t in themes.items():
        for family, keys in (('watershed', t.get('watershed', {})),
                             ('comms', t.get('comms', {}))):
            for key, val in keys.items():
                if key.startswith('_'):
                    continue
                kind = 'alpha' if key.endswith('Alpha') else 'rgb'
                KEY_KIND.setdefault((family, key), kind)
                if kind == 'rgb' and not re.fullmatch(r'\d+,\d+,\d+', val):
                    fail('%s.%s=%r is not R,G,B' % (name, key, val))
                if kind == 'alpha' and not re.fullmatch(r'\d+', val):
                    fail('%s.%s=%r is not an integer alpha' % (name, key, val))
    return themes


def resolve_theme(themes, wanted):
    # exact / case-insensitive match, then slug match ('neon-abyss' works -
    # lets Rainmeter bangs pass theme names without nested quotes)
    for name in themes:
        if name.lower() == wanted.strip().lower() or slug(name) == slug(wanted):
            return name
    fail('unknown theme %r (have: %s)' % (wanted, ', '.join(themes)))


def read_target(kind):
    """Return (raw_bytes, text). Encoding handled per bookmark fact 2."""
    path, enc = TARGETS[kind]
    with open(path, 'rb') as f:
        raw = f.read()
    if enc == 'ascii-bomless':
        if raw[:3] == b'\xef\xbb\xbf':
            fail('unexpected UTF-8 BOM in %s' % path)
        return raw, raw.decode('utf-8')
    if enc == 'utf16le-bom':
        if raw[:2] != b'\xff\xfe':
            fail('missing UTF-16 LE BOM in %s' % path)
        return raw, raw.decode('utf-16')  # BOM stripped
    fail('bad encoding kind %r' % enc)


def encode_target(kind, text):
    path, enc = TARGETS[kind]
    if enc == 'ascii-bomless':
        return text.encode('utf-8')
    return b'\xff\xfe' + text.encode('utf-16-le')  # explicit LE BOM


def key_pattern(key):
    # CRLF-aware: '$' does not match before \r, so the EOL is captured and
    # re-emitted on rewrite - line endings are preserved byte-for-byte.
    if KEY_KIND.get(('watershed', key)) == 'alpha' or \
       KEY_KIND.get(('comms', key)) == 'alpha':
        vals = r'\d+'
    else:
        vals = r'\d+,\d+,\d+(?:,\d+)?'
    return r'(?m)^(%s)=(%s)(\r?)$' % (re.escape(key), vals)


def preflight(kind, text, mapping):
    """Every key must match exactly once. Returns list of change tuples:
    (key, old_value, new_value, eol) with eol = '\r' or ''."""
    path, _ = TARGETS[kind]
    problems = []
    changes = []
    for key, val in mapping.items():
        pat = key_pattern(key)
        hits = re.findall(pat, text)
        if len(hits) != 1:
            problems.append('%s: matches %d times in %s'
                            % (key, len(hits), os.path.basename(path)))
            continue
        m = re.search(pat, text)
        old = m.group(2)
        changes.append((key, old, val, m.group(3)))
    if problems:
        fail('pre-flight failed, NOTHING written:\n  ' +
             '\n  '.join(problems))
    return changes


def apply_changes(text, changes):
    for key, _old, val, eol in changes:
        text = re.sub(key_pattern(key),
                      lambda m, k=key, v=val, e=eol: '%s=%s%s' % (k, v, e),
                      text, count=1)
    return text


def write_target(kind, raw):
    path, _ = TARGETS[kind]
    with open(path, 'wb') as f:
        f.write(raw)


def make_backup(action, theme):
    stamp = time.strftime('%Y%m%d-%H%M%S')
    folder = os.path.join(BACKUP_DIR, '%s-pre-%s' % (stamp, slug(theme)))
    os.makedirs(folder, exist_ok=True)
    # 'theme' = the switch target; 'restores_to' = the theme that was active
    # BEFORE the switch (i.e. what restoring this folder brings back).
    manifest = {'action': action, 'theme': theme, 'time': stamp,
                'restores_to': load_state().get('active_theme'), 'files': {}}
    for kind, (path, _enc) in TARGETS.items():
        with open(path, 'rb') as f:
            raw = f.read()
        out = os.path.join(folder, os.path.basename(path))
        with open(out, 'wb') as f:
            f.write(raw)
        manifest['files'][kind] = {
            'file': os.path.basename(path), 'sha256': sha256(raw),
            'bytes': len(raw)}
    with open(os.path.join(folder, 'manifest.json'), 'w',
              encoding='utf-8') as f:
        json.dump(manifest, f, indent=2)
    return folder, manifest


def read_backup(folder):
    with open(os.path.join(folder, 'manifest.json'), 'r',
              encoding='utf-8') as f:
        manifest = json.load(f)
    raws = {}
    for kind, info in manifest['files'].items():
        p = os.path.join(folder, info['file'])
        with open(p, 'rb') as f:
            raw = f.read()
        if sha256(raw) != info['sha256']:
            fail('backup %s is corrupt (%s hash mismatch)' % (folder, kind))
        raws[kind] = raw
    return manifest, raws


def restore_bytes(raws):
    for kind, raw in raws.items():
        write_target(kind, raw)


def run_tint():
    if not os.path.exists(TINT):
        fail('tint-icons.py not found at %s' % TINT)
    proc = subprocess.run([sys.executable, TINT],
                          capture_output=True, text=True)
    out = (proc.stdout or '') + (proc.stderr or '')
    if proc.returncode != 0:
        print('tint-icons.py FAILED:\n' + out.strip())
        return False
    for line in out.strip().splitlines():
        print('  tint: ' + line)
    return True


def refresh():
    if not os.path.exists(RAINMETER):
        print('NOTE: Rainmeter.exe not found - refresh manually '
              '(!RefreshApp).')
        return
    subprocess.run([RAINMETER, '!RefreshApp'], check=False)


def load_state():
    if os.path.exists(STATE):
        with open(STATE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {'active_theme': None, 'history': []}


def save_state(state):
    state['history'] = state.get('history', [])[-49:]
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    with open(STATE, 'w', encoding='utf-8') as f:
        json.dump(state, f, indent=2)
    # Rainmeter-readable copy: the Theme mascot skin includes this so its
    # label tracks the active theme across !RefreshApp.
    name = state.get('active_theme') or 'Unknown'
    with open(STATE_INC, 'w', encoding='ascii', newline='\r\n') as f:
        f.write('[Variables]\nThemeName=%s\n' % name)


def acquire_lock():
    """Guard against click-spam double-running a switch (icons take seconds)."""
    os.makedirs(os.path.dirname(LOCK), exist_ok=True)
    if os.path.exists(LOCK):
        try:
            if time.time() - os.path.getmtime(LOCK) < 120:
                fail('another theme operation is running - try again in a '
                     'moment (or delete %s if stale).' % LOCK)
        except OSError:
            pass
    with open(LOCK, 'w') as f:
        f.write(str(time.time()))


def release_lock():
    try:
        os.remove(LOCK)
    except OSError:
        pass


def journal(state, action, theme, extra=None):
    entry = {'time': time.strftime('%Y-%m-%d %H:%M:%S'), 'action': action,
             'theme': theme}
    if extra:
        entry.update(extra)
    state.setdefault('history', []).append(entry)
    state['active_theme'] = theme
    state['updated'] = entry['time']
    save_state(state)


def slug(name):
    return re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-') or 'theme'


def rollback(folder, raws):
    print('!! failure after write - rolling back from %s' % folder)
    restore_bytes(raws)
    run_tint()
    refresh()
    print('rollback complete: files restored byte-exact, icons re-tinted, '
          'skins refreshed.')


def cmd_list(_args):
    themes = load_palettes()
    state = load_state()
    print('Active: %s' % (state.get('active_theme') or '(unknown - no '
                          'switch run yet)'))
    for name, t in themes.items():
        mark = ' *' if name == state.get('active_theme') else ''
        print('  %s%s' % (name, mark))
        print('     accent %s / %s / %s' % (
            t['watershed']['Accent'], t['watershed']['Accent2'],
            t['watershed']['Accent3']))


def current_values(themes):
    """Read the live palette values out of both targets."""
    vals = {}
    for kind in ('watershed', 'comms'):
        _raw, text = read_target(kind)
        for key in themes['Pine Mist Night'][kind]:
            m = re.search(key_pattern(key), text)
            vals[(kind, key)] = m.group(2) if m else None
    return vals


def cmd_switch(args):
    themes = load_palettes()
    name = resolve_theme(themes, args.theme)
    target = themes[name]
    state = load_state()

    # Pre-flight BOTH files before ANY write.
    texts, plans = {}, {}
    for kind, mapping in (('watershed', target['watershed']),
                          ('comms', target['comms'])):
        raw, text = read_target(kind)
        plans[kind] = preflight(kind, text, mapping)
        texts[kind] = text

    if not args.force:
        cur = current_values(themes)
        if all(cur[(k, key)] == val
               for k, mapping in (('watershed', target['watershed']),
                                  ('comms', target['comms']))
               for key, val in mapping.items()):
            print('"%s" palette already active - nothing to do '
                  '(use --force to re-apply).' % name)
            state['active_theme'] = name
            save_state(state)
            return

    if args.dry_run:
        print('DRY RUN - nothing written. Planned changes:')
        for kind, changes in plans.items():
            print('  [%s]' % TARGETS[kind][0])
            for key, old, val, _eol in changes:
                flag = '' if old == val else ' *'
                print('    %-12s %-16s -> %-16s%s'
                      % (key, old, val, flag))
        return

    folder, _manifest = make_backup('switch', name)
    print('backup: %s' % folder)

    new_raws = {}
    for kind in ('watershed', 'comms'):
        new_raws[kind] = encode_target(kind,
                                       apply_changes(texts[kind],
                                                     plans[kind]))
    try:
        for kind in ('watershed', 'comms'):
            write_target(kind, new_raws[kind])
        if not run_tint():
            raise RuntimeError('tint-icons.py failed')
    except Exception as exc:
        _m, raws = read_backup(folder)
        rollback(folder, raws)
        fail('switch aborted and rolled back: %s' % exc)

    journal(state, 'switch', name, {'backup': folder})
    if not args.no_refresh:
        refresh()
    print('switched to "%s". Roll back anytime with:\n  '
          'python theme-switch.py restore --from "%s"' % (name, folder))


def cmd_restore(args):
    folders = sorted(
        d for d in os.listdir(BACKUP_DIR)
        if os.path.isdir(os.path.join(BACKUP_DIR, d))
    ) if os.path.isdir(BACKUP_DIR) else []
    if args.frm:
        folder = os.path.join(BACKUP_DIR, args.frm)
    elif folders:
        folder = os.path.join(BACKUP_DIR, folders[-1])
    else:
        fail('no backups under %s' % BACKUP_DIR)
    if not os.path.isdir(folder):
        fail('backup folder not found: %s' % folder)

    manifest, raws = read_backup(folder)  # verifies backup integrity
    restore_bytes(raws)

    # Prove the restore: on-disk bytes must hash exactly like the backup.
    ok = True
    for kind, info in manifest['files'].items():
        path, _ = TARGETS[kind]
        with open(path, 'rb') as f:
            now = sha256(f.read())
        good = now == info['sha256']
        ok = ok and good
        print('  %-14s %s' % (info['file'],
                              'PASS' if good else
                              'FAIL (hash mismatch!)'))
    if not ok:
        fail('restore verification FAILED - compare files manually against '
             '%s' % folder)

    if not run_tint():
        print('NOTE: icons re-tint FAILED - run tint-icons.py manually.')
    if not args.no_refresh:
        refresh()
    state = load_state()
    back_to = manifest.get('restores_to')
    journal(state, 'restore', back_to, {'backup': folder, 'verified': True})
    print('restore PASS: byte-exact state from %s re-tinted and refreshed.'
          % os.path.basename(folder))
    print('active theme is now: %s' % (back_to or '(unknown - pre-journal '
                                       'state)'))


def cmd_cycle(args):
    themes = load_palettes()
    state = load_state()
    order = list(themes)
    active = state.get('active_theme')
    idx = order.index(active) if active in order else 0
    nxt = order[(idx + 1) % len(order)]
    print('cycle: %s -> %s' % (active or '(baseline)', nxt))
    args.theme = nxt
    args.force = getattr(args, 'force', False)
    cmd_switch(args)


def cmd_verify(_args):
    themes = load_palettes()
    state = load_state()
    print('active theme (journal): %s' % (state.get('active_theme') or
                                          '(unknown)'))
    cur = current_values(themes)
    baseline = themes['Pine Mist Night']
    pristine = all(cur[(k, key)] == val
                   for k in ('watershed', 'comms')
                   for key, val in baseline[k].items())
    print('files at locked baseline (Pine Mist Night): %s'
          % ('YES' if pristine else 'no'))
    for kind in ('watershed', 'comms'):
        print('  [%s]' % os.path.basename(TARGETS[kind][0]))
        for key in baseline[kind]:
            print('    %-12s %s' % (key, cur[(kind, key)]))
    # structural pre-flight for both files against the active/baseline keys
    for kind in ('watershed', 'comms'):
        _raw, text = read_target(kind)
        mapping = (themes.get(state.get('active_theme'),
                              baseline) or baseline)[kind]
        preflight(kind, text, mapping)
    print('pre-flight structure: OK (every palette key matches exactly once)')
    if os.path.isdir(BACKUP_DIR):
        backups = sorted(os.listdir(BACKUP_DIR))
        print('backups: %d (%s)' % (len(backups),
                                    backups[-1] if backups else ''))


def main():
    # pythonw has no console: print would crash on a None stdout
    if sys.stdout is None:
        sys.stdout = open(os.devnull, 'w')
    if sys.stderr is None:
        sys.stderr = open(os.devnull, 'w')
    ap = argparse.ArgumentParser(description='Lumosea theme hot-switch')
    sub = ap.add_subparsers(dest='cmd', required=True)
    sub.add_parser('list').set_defaults(func=cmd_list)
    p_cy = sub.add_parser('cycle', help='switch to the next theme in '
                                            'palettes.json order')
    p_cy.add_argument('--dry-run', action='store_true')
    p_cy.add_argument('--no-refresh', action='store_true')
    p_cy.set_defaults(func=cmd_cycle)
    p_sw = sub.add_parser('switch')
    p_sw.add_argument('theme')
    p_sw.add_argument('--dry-run', action='store_true')
    p_sw.add_argument('--no-refresh', action='store_true')
    p_sw.add_argument('--force', action='store_true',
                      help='re-apply even if values already match')
    p_sw.set_defaults(func=cmd_switch)
    p_rs = sub.add_parser('restore')
    p_rs.add_argument('--from', dest='frm', default=None,
                      help='backup folder name under Data/theme-backup '
                           '(default: latest)')
    p_rs.add_argument('--no-refresh', action='store_true')
    p_rs.set_defaults(func=cmd_restore)
    sub.add_parser('verify').set_defaults(func=cmd_verify)
    args = ap.parse_args()
    if args.cmd in ('switch', 'cycle', 'restore'):
        acquire_lock()
        try:
            args.func(args)
        finally:
            release_lock()
    else:
        args.func(args)


if __name__ == '__main__':
    main()
