"""The settings of the vises and the gripper, the way a person writes them, and as a text file on a USB stick."""
FT, TURN, PER, LBN = 1.3558, .125, 5.818, 96.4      # Nm in a ft-lb; inches the vise jaw moves in one turn of its screw; mm the gripper's jaws move in one turn; lb of grip for one Nm
_same = lambda v, b: v

# (number in the program, name, unit, least, most, decimals, from the drive's number, to the drive's number). b: the gripper's opening when fully closed, in mm
VISE = [
    (1, 'Torque', 'ft-lb', 1.25, 30, 2, lambda v, b: v / FT, lambda v, b: v * FT),
    (2, 'Opens by', 'in', .02, 1, 3, lambda v, b: v * TURN, lambda v, b: v / TURN),
    (3, 'Part may vary', 'in', 0, .25, 3, lambda v, b: v * TURN, lambda v, b: v / TURN),
    (10, 'Clamp sensor', '1 or 0', 0, 1, 0, _same, _same),
    (9, 'Speed in the open', 'rpm', 5, 50, 0, _same, _same),
    (6, 'Torque correction', 'x', .5, 1.5, 3, _same, _same),
    (7, 'Drag in the joint', 'Nm', 0, 5, 2, _same, _same),
    (8, 'Closing direction', '1 or -1', -1, 1, 0, _same, _same),
]
_wide, _turns = lambda v, b: (b + v * PER) / 25.4, lambda v, b: (v * 25.4 - b) / PER
GRIPPER = [
    (11, 'Finger tooth', '0 to 28', 0, 28, 0, lambda v, b: (90.5 - v) / 3.175, lambda v, b: 90.5 - v * 3.175),      # first, because the widths count from it
    (1, 'Grip', 'lb', 20, 180, 0, lambda v, b: max(0, (v - .1) * LBN), lambda v, b: v / LBN + .1),
    (2, 'Opens to', 'in', .1, 5.2, 3, _wide, _turns),
    (4, 'Smallest part', 'in', 0, 5.2, 3, _wide, _turns),
    (3, 'Largest part', 'in', 0, 5.2, 3, lambda v, b: _wide(v, b) if v > 0 else 0, lambda v, b: max(.01, _turns(v, b)) if v > 0 else 0),      # 0 = do not check
    (5, 'Parked at', 'in', 0, 5.2, 3, _wide, _turns),
    (9, 'Speed in the open', 'rpm', 20, 180, 0, _same, _same),
    (6, 'Grip correction', 'x', .5, 1.5, 3, _same, _same),
    (7, 'Drag in the joint', 'Nm', 0, 5, 2, _same, _same),
    (8, 'Closing direction', '1 or -1', -1, 1, 0, _same, _same),
]
UNITS = {1: ('Vise 1', VISE), 2: ('Vise 2', VISE), 3: ('Gripper', GRIPPER)}


def shown(units):
    """from the radio board's report: {1: [[number, name, unit, value, least, most], ...], ...}. value None = not heard yet"""
    out = {}
    for u in units:
        s, table = u['set'], UNITS[u['u']][1]
        base = s[11] if len(s) > 11 and s[11] is not None else 90.5
        out[u['u']] = [[k, n, unit, None if s[k] is None else round(to(s[k], base), d), lo, hi] for k, n, unit, lo, hi, d, to, fr in table]
    return out


def order(unit, key, value, units):
    """the line for the radio board that sets one value. Raises ValueError with a reason"""
    row = next((r for r in UNITS[unit][1] if r[0] == key), None) if unit in UNITS else None
    if not row:
        raise ValueError('No such setting')
    k, name, what, lo, hi, d, to, fr = row
    if not value == value or not lo <= value <= hi:
        raise ValueError('%s goes from %g to %g' % (name, lo, hi))
    if key == 8 and value not in (-1, 1) or key == 10 and value not in (0, 1) or key == 11 and value != int(value):
        raise ValueError('%s: %s' % (name, what))
    s = next((u['set'] for u in units if u['u'] == unit), [])
    base = s[11] if len(s) > 11 and s[11] is not None else 90.5
    return 's %d %d %.6g' % (unit, key, fr(value, base))


def write(units, when=''):
    """the text of SETTINGS.txt"""
    out = ['Settings of the vise cell' + (', ' + when if when else ''), 'Change the numbers after the = signs. Loading it back shows you every change before it counts.', '']
    for u, rows in shown(units).items():
        out.append('[%s]' % UNITS[u][0])
        out += ['%s = %s   (%s)' % (n, '?' if v is None else ('%g' % v), unit) for k, n, unit, v, lo, hi in rows] + ['']
    return '\r\n'.join(out)


def read(text, units):
    """what loading this text would change: [[unit, key, 'Vise 1', 'Torque', old, new, 'ft-lb'], ...]. Raises ValueError naming the line that is wrong"""
    names = {v[0].lower(): k for k, v in UNITS.items()}
    now = {u: {r[0]: r for r in rows} for u, rows in shown(units).items()}
    u, out = None, []
    for i, line in enumerate(text.replace('\r', '').split('\n'), 1):
        t = line.split('(')[0].strip()
        if t.startswith('['):
            u = names.get(t.strip('[] ').lower())
            if not u:
                raise ValueError('Line %d: there is no unit called %s' % (i, t.strip('[] ')[:20]))
            continue
        if '=' not in t or not u:
            continue
        name, value = (x.strip() for x in t.split('=', 1))
        row = next((r for r in UNITS[u][1] if r[1].lower() == name.lower()), None)
        if not row:
            raise ValueError('Line %d: %s has no setting called %s' % (i, UNITS[u][0], name[:30]))
        if value == '?':
            continue
        try:
            v = float(value)
            order(u, row[0], v, units)
        except ValueError as e:
            raise ValueError('Line %d: %s' % (i, e if 'could not' not in str(e) else '%s is not a number' % value[:20]))
        old = now.get(u, {}).get(row[0], [None] * 4)[3]
        if u in now and (old is None or abs(old - v) > .6 * 10 ** -row[5]):
            out.append([u, row[0], UNITS[u][0], row[1], old, v, row[2]])
    return out
