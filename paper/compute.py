"""Hermetic exact replay for Draft 4 of the k-player War manuscript.

This script emits selected values and table rows from closed-form formulas
and game simulations. It derives the Lean counts from `lean-inputs/`.
It checks the increasing-putback witness periods and the cycle lengths in
the block permutation figure without emitting them as values. It does not
rerun the archived C searches.

The script reads no manuscript file
and makes no network request; its only inputs are the copied Lean receipt
files under `lean-inputs/` beside this script (found from any working
directory), whose digests it checks against the receipt.
All arithmetic is exact integer arithmetic (no floating point).

What it replays:
* the closed forms C(k), P(k), |R_k|, U(k), L(k) for k = 2..12 and the
  growth factors P(k) / P(k - 1);
* the canonical rotating witnesses of Box 1 (k = 2, 3, 4) and the
  period-6 hand trace of Table 1;
* the exhaustive census of all-active states for k = 2 (n = 2..7) and for
  k = 3..6 below C(k) (n = k..7), under decreasing putback, and the
  exhaustive census of k = 2, 3 under increasing putback;
* direct first returns of rotating states for k = 2..7;
* the k-turn block slot permutation Phi for every k = 2..40;
* the full partition of R_3 into orbits and the free seat action;
* the Barnes G coincidence U(k) = G(2k) for k = 2, 3, 4 only;
* the Lean 4 library counts, read from the copied receipt files.
"""

from __future__ import annotations

# Standard Library
import hashlib
import itertools
import json
import math
import re
from pathlib import Path

# First Party
from ouropen_emit import Emitter

# Search parameters (not results).
K_TABLE_MAX = 12        # closed-form table, k = 2..K_TABLE_MAX
K_BIG_TABLE_MAX = 5     # |R_k|, U(k), L(k) table, k = 2..K_BIG_TABLE_MAX
N_CENSUS_MAX = 7        # exhaustive census, n <= N_CENSUS_MAX
K_CENSUS_MAX = 6        # census below C(k) for k = 3..K_CENSUS_MAX
K_FIRST_RETURN_MAX = 7  # direct first-return simulation, k = 2..K
K_PHI_MAX = 40          # block permutation sweep, k = 2..K_PHI_MAX
K_INC_MAX = 12          # increasing-putback band family checked to here
K_BOX = (2, 3, 4)       # Box 1 witnesses
STANDARD_AXIOMS = frozenset({'propext', 'Quot.sound', 'Classical.choice'})
# SHA-256 of the six lean-inputs/ copies, pinned independently of the copied
# receipt (sources: findings/k-player-war-smallest-cycle-and-period/lean).
PINNED_SHA256 = {
    'lean-receipt.json':
        '1e7a15d3379cb7fcd7cf3b4b7cf768a000d17a072a67b344548681472eaba4f6',
    'lean-fidelity.json':
        '300a3cbffdfae0e0cdba281b5057d5c80f662e6fe64fcd83bfdd8c07d475dee1',
    'lean-axioms.txt':
        'baa593e263f0a088cdd42e442c95213fca38724b7cfbe625290c6e08704c1574',
    'Verify.lean.txt':
        '94f30a600b2a263e67e0dd9dad382a5424cb4c6f8bac8c9b292a274a8efe193d',
    'Sanity.lean.txt':
        '470dc3f2e333bd38c8e9c6c03ffac5424b7d704be41ba39b137a538f2d28aed1',
    'lean-toolchain.txt':
        'ca5f1f601d34c49079e38d7e7041eb0f2a9c227fbc1df0f404820069a052330c',
}
# The canonical full-kernel Lean receipt and fidelity record share this exact
# sources_sha256 digest (retained as fallback when a reader copy omits mode).
LEAN_BASE_SOURCES_SHA256 = (
    '6bf130b6b1bc7c53c5f82d7e81d27160da0e63c80c08a71b8579c91d1289b426')
HERE = Path(__file__).resolve().parent
LEAN_DIR = 'lean-inputs'

AUXILIARY = frozenset({
    'k_table_max', 'k_big_table_max', 'phi_k_lo',
})


class PaperEmitter(Emitter):
    """Emitter that flags replay-record values not typeset in the paper."""

    def emit(self, key, value, **kw):
        kw.setdefault('auxiliary', key in AUXILIARY)
        return super().emit(key, value, **kw)


# ---------------------------------------------------------------------------
# Closed forms
# ---------------------------------------------------------------------------

def exact_div(a, b):
    q, r = divmod(a, b)
    if r != 0:
        raise ArithmeticError(f'{a} is not divisible by {b}')
    return q


def pentagonal(k):
    return exact_div(k * (3 * k - 1), 2)


def period(k):
    return math.lcm(*range(1, 2 * k))


def rotating_count(k):
    return math.prod(math.factorial(k + j) for j in range(k))


def unlabeled(k):
    return exact_div(rotating_count(k), period(k))


def labeled(k):
    return math.factorial(k) * unlabeled(k)


def barnes_g(m):
    """Barnes G(m) = 0! 1! ... (m - 2)! for integers m >= 2."""
    return math.prod(math.factorial(i) for i in range(m - 1))


# ---------------------------------------------------------------------------
# The game
# ---------------------------------------------------------------------------

def place_layout(k):
    whole = list(range(k))
    return [whole] + [list(range(i, k)) + whole for i in range(1, k)]


def place_bands(k):
    bands, top = [], pentagonal(k)
    for j in range(k):
        bands.append(list(range(top, top - (k + j), -1)))
        top -= k + j
    return bands


def rotating_state(k, bands=None):
    if bands is None:
        bands = place_bands(k)
    feed = [iter(b) for b in bands]
    return tuple(tuple(next(feed[j]) for j in seat)
                 for seat in place_layout(k))


def war_step(state, decreasing=True):
    active = [i for i, p in enumerate(state) if p]
    if len(active) < 2:
        return state
    shown = [state[i][0] for i in active]
    winner = active[shown.index(max(shown))]
    trick = tuple(sorted(shown, reverse=decreasing))
    out = [p[1:] for p in state]
    out[winner] = out[winner] + trick
    return tuple(out)


def winner_of(state):
    active = [i for i, p in enumerate(state) if p]
    shown = [state[i][0] for i in active]
    return active[shown.index(max(shown))]


def first_return(state, limit, decreasing=True):
    cur = state
    for t in range(1, limit + 1):
        cur = war_step(cur, decreasing)
        if not all(cur):
            return None
        if cur == state:
            return t
    return None


def minimal_period(state, limit):
    cur = state
    for t in range(1, limit + 1):
        cur = war_step(cur)
        if cur == state:
            return t
    return None


def all_active_states(k, n):
    for perm in itertools.permutations(range(1, n + 1)):
        for cuts in itertools.combinations(range(1, n), k - 1):
            edges = (0,) + cuts + (n,)
            yield tuple(perm[edges[i]:edges[i + 1]] for i in range(k))


def census(k, n, decreasing=True):
    """All-active states of War_k(n) and the all-active cycle states.

    Returns `(total, cycles)` where `cycles` maps every state on an
    all-active cycle to its cycle length. Leaving the all-active set ends a
    path, since an empty pile never refills.
    """
    succ = {st: war_step(st, decreasing) for st in all_active_states(k, n)}
    seen, cycles = set(), {}
    for start in succ:
        if start in seen:
            continue
        path, idx, cur = [], {}, start
        while cur in succ and cur not in seen:
            if cur in idx:
                loop = path[idx[cur]:]
                for node in loop:
                    cycles[node] = len(loop)
                break
            idx[cur] = len(path)
            path.append(cur)
            cur = succ[cur]
        seen.update(path)
    return len(succ), cycles


def seat_sort(state):
    k = len(state)
    if sorted(len(p) for p in state) != list(range(k, 2 * k)):
        return None
    return tuple(sorted(state, key=lambda p: (2 * k - len(p)) % k))


def is_rotating(state):
    canon = seat_sort(state)
    if canon is None:
        return False
    k = len(canon)
    by_place = [[] for _ in range(k)]
    for pile, places in zip(canon, place_layout(k)):
        for card, j in zip(pile, places):
            by_place[j].append(card)
    return all(min(by_place[j]) > max(by_place[j + 1])
               for j in range(k - 1))


def phi_cycles(k):
    """Cycle lengths of the k-turn slot permutation, grouped by place."""
    start = rotating_state(k)
    cur = start
    sizes = [tuple(len(p) for p in cur)]
    for _ in range(k):
        cur = war_step(cur)
        sizes.append(tuple(len(p) for p in cur))
    if sizes[-1] != sizes[0] or any(s == sizes[0] for s in sizes[1:-1]):
        return None
    where = {card: (seat, idx)
             for seat, pile in enumerate(cur)
             for idx, card in enumerate(pile)}
    phi = {(seat, idx): where[card]
           for seat, pile in enumerate(start)
           for idx, card in enumerate(pile)}
    layout = place_layout(k)
    seen, by_place = set(), {j: [] for j in range(k)}
    for slot in phi:
        if slot in seen:
            continue
        length, node, places = 0, slot, set()
        while node not in seen:
            seen.add(node)
            places.add(layout[node[0]][node[1]])
            node, length = phi[node], length + 1
        if len(places) != 1:
            return None
        by_place[places.pop()].append(length)
    return by_place


def phi_ok(k):
    by_place = phi_cycles(k)
    if by_place is None:
        return False
    for j in range(k):
        g = math.gcd(k, j)
        if sorted(by_place[j]) != [exact_div(k + j, g)] * g:
            return False
    order = math.lcm(*(x for v in by_place.values() for x in v))
    return k * order == period(k)


def band_state(k):
    """Increasing-putback witness at n = k(k+1)/2 (Increasing putback paragraph in Section 4.1).

    Bands B_0 < ... < B_{k-1} of consecutive ranks with |B_j| = j + 1; seat i
    starts with one card of each of B_i, ..., B_{k-1}, in that order.
    """
    bands, lo = [], 1
    for j in range(k):
        bands.append(list(range(lo, lo + j + 1)))
        lo += j + 1
    return tuple(tuple(bands[j][i] for j in range(i, k)) for i in range(k))


def band_cycle_ok(k):
    """The band state lies on an all-active increasing-putback cycle."""
    start = band_state(k)
    cur, seen = start, {start}
    while True:
        cur = war_step(cur, decreasing=False)
        if not all(cur):
            return False
        if cur == start:
            return sum(len(p) for p in start) == exact_div(k * (k + 1), 2)
        if cur in seen:
            return False
        seen.add(cur)


def barnes_q(k):
    """Q_k = U(k) / G(2k) = (2k-1)! / (P(k) prod_{i<k} i!) as (num, den)."""
    num = math.factorial(2 * k - 1)
    den = period(k) * math.prod(math.factorial(i) for i in range(k))
    return num, den


def r3_orbits():
    """Partition R_3 into orbits; check freeness of the seat action."""
    k = 3
    pool = {
        rotating_state(k, pick)
        for pick in itertools.product(
            *(itertools.permutations(b) for b in place_bands(k)))
    }
    visited, orbits, sizes = set(), 0, set()
    perms = [p for p in itertools.permutations(range(k))
             if p != tuple(range(k))]
    per = period(k)
    for st in sorted(pool):
        if st in visited:
            continue
        orbits += 1
        cur, labels, canons = st, set(), []
        for _ in range(per):
            labels.add(cur)
            canons.append(seat_sort(cur))
            cur = war_step(cur)
        assert cur == st and len(labels) == per
        assert set(canons) <= pool
        for p in perms:
            assert tuple(st[i] for i in p) not in labels
        sizes.add(len(set(canons)))
        visited |= set(canons)
    return len(pool), orbits, sizes


# ---------------------------------------------------------------------------
# Box 1 (the same functions appear verbatim in the manuscript)
# ---------------------------------------------------------------------------

def box_step(s):
    act = [i for i, p in enumerate(s) if p]
    if len(act) < 2:
        return s
    sh = [s[i][0] for i in act]
    w = act[sh.index(max(sh))]
    tr = tuple(sorted(sh, reverse=True))
    return tuple(p[1:] + (tr if i == w else ())
                 for i, p in enumerate(s))


def box_rotating(k):
    seats = [range(k)] + [[*range(i, k), *range(k)]
                          for i in range(1, k)]
    top, bands = k * (3 * k - 1) // 2, []
    for j in range(k):
        bands.append(iter(range(top, top - k - j, -1)))
        top -= k + j
    return tuple(tuple(next(bands[j]) for j in seat)
                 for seat in seats)


def box_run():
    out = []
    for k in (2, 3, 4):
        s, p = box_rotating(k), math.lcm(*range(1, 2 * k))
        c = s
        for t in range(1, p + 1):
            c = box_step(c)
            assert (c == s) == (t == p)
        out.append(p)
    return out


# ---------------------------------------------------------------------------
# Lean receipt
# ---------------------------------------------------------------------------

def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def lean_dir():
    """Return the `lean-inputs/` folder: beside this script first, so a
    replay from any working directory (repository, sandbox stage or the
    root of an unpacked checker archive) reads the same pinned copies."""
    for cand in (HERE / LEAN_DIR, Path.cwd() / LEAN_DIR):
        if cand.joinpath('lean-receipt.json').is_file():
            return cand
    raise FileNotFoundError(
        f'{LEAN_DIR}/lean-receipt.json not found beside compute.py '
        'or under the working directory')


def read_bytes(name):
    return lean_dir().joinpath(name).read_bytes()


def lean_counts():
    receipt = json.loads(read_bytes('lean-receipt.json').decode('utf-8'))
    fidelity = json.loads(read_bytes('lean-fidelity.json').decode('utf-8'))
    axioms = read_bytes('lean-axioms.txt')
    verify = read_bytes('Verify.lean.txt')
    sanity = read_bytes('Sanity.lean.txt')
    toolchain = read_bytes('lean-toolchain.txt').decode('utf-8')
    files = receipt['per_file_sha256']
    pinned_ok = all(sha256_bytes(read_bytes(name)) == digest
                    for name, digest in PINNED_SHA256.items())
    # The checker archive ships reader copies of the receipt and the fidelity
    # record with reviewer metadata removed (the archive re-pins their
    # digests). A field missing from a reader copy falls back as noted.
    accepted_sources = {receipt['sources_sha256']}
    if receipt.get('mode') == 'comment_only_certified':
        base_sha = (receipt.get('comment_only_certified_from') or {}).get(
            'base_sources_sha256')
        if base_sha == LEAN_BASE_SOURCES_SHA256:
            accepted_sources.add(base_sha)
    elif 'mode' not in receipt:
        # Reader copy: the certification record is omitted; use the pin.
        accepted_sources.add(LEAN_BASE_SOURCES_SHA256)
    ok_digests = (
        pinned_ok
        and receipt['status'] == 'PASS'
        and sha256_bytes(axioms) == receipt['axioms_stdout_sha256']
        and sha256_bytes(verify) == files[
            'KPlayerWarSmallestCycleAndPeriod/Verify.lean']
        and sha256_bytes(sanity) == files[
            'KPlayerWarSmallestCycleAndPeriod/Sanity.lean']
        and fidelity['sources_sha256'] in accepted_sources
    )
    verify_txt = verify.decode('utf-8')
    decls = re.findall(r'^#print axioms\s+(\S+)', verify_txt, re.M)
    ax_txt = axioms.decode('utf-8')
    ax_sets = {}
    for m in re.finditer(
        r"'(\S+)'\s+(?:depends on axioms:\s*\[([^\]]*)\]"
        r"|does not depend on any axioms)",
        ax_txt,
    ):
        body = m.group(2)
        ax_sets[m.group(1)] = (
            {a.strip() for a in body.split(',') if a.strip()}
            if body is not None else set()
        )
    nonstandard = sum(1 for v in ax_sets.values()
                      if not v <= STANDARD_AXIOMS)
    # T2e (lcm_upTo_eq_lcm_upper_half) is a classical supporting identity,
    # classed as a secondary result rather than a headline main result.
    secondary_demoted = {'T2e'}
    claims = fidelity['claims']
    main = [
        c for c in claims
        if c['is_main']
        and (c.get('id') or c.get('claim_id')) not in secondary_demoted
    ]
    exact = [c for c in claims
             if c['fidelity'] == 'exact' and c['counts_as_lean']]
    main_exact = [c for c in main
                  if c['fidelity'] == 'exact' and c['counts_as_lean']]
    san = receipt['sanity']
    sanity_txt = sanity.decode('utf-8')
    sanity_decls = re.findall(r'^theorem\s+(\S+)', sanity_txt, re.M)
    # Classify the sanity theorems by name: witnesses end in _nonvacuous,
    # planted-mutant tests carry a not_ component, the rest are affirmative.
    nonvac = [d for d in sanity_decls if d.endswith('_nonvacuous')]
    negative = [d for d in sanity_decls
                if d not in nonvac and re.search(r'(^|_)not_', d)]
    positive = [d for d in sanity_decls
                if d not in nonvac and d not in negative]
    # The receipt's strict fidelity summary must pass with every claim exact.
    # The full fidelity record also carries the auditor rows (one blind PASS,
    # no blocking reds); the reader copy omits them, and there the summary
    # stands alone.
    summary = receipt['fidelity']
    summary_ok = (
        summary['ok'] is True and summary['strict'] is True
        and summary['total_claims'] == len(claims)
        and summary['exact_lean_claims'] == len(exact))
    auditors = fidelity.get('auditors')
    if auditors is None:
        blind_ok = summary_ok
    else:
        blind = [a for a in auditors
                 if (a.get('blind') or a.get('locked_sandbox'))
                 and a.get('verdict') == 'PASS']
        blind_ok = (summary_ok and len(blind) == 1
                    and sum(a['blocking_reds'] for a in blind) == 0)
    # Every arithmetic footgun sign-off is justified and, where the receipt
    # lists the flagged footguns (the reader copy omits the list), the
    # sign-offs match them one for one.
    signoffs = fidelity['footgun_signoffs']
    flagged = receipt.get('spec_footguns')
    footguns_ok = (
        all(str(s.get('justification') or '').strip() for s in signoffs)
        and (flagged is None
             or sorted((s['kind'], s['declaration']) for s in signoffs)
             == sorted((f['kind'], f['declaration']) for f in flagged)))
    return {
        'ok_digests': ok_digests,
        'decls': len(decls),
        'decl_names': decls,
        'axiom_decls': set(ax_sets) == {d for d in decls},
        'nonstandard': nonstandard,
        'receipt_decls': receipt['declarations_verified'],
        'claims': len(claims),
        'main': len(main),
        'exact': len(exact),
        'main_exact': len(main_exact),
        'nonvacuous': len(nonvac),
        'positive': len(positive),
        'negative': len(negative),
        'sanity_matches_receipt': (
            len(nonvac) == san['nonvacuous_witnesses']
            and len(positive) == san['positive_tests']
            and len(negative) == san['negative_tests']),
        'witness_targets': sorted(d[:-len('_nonvacuous')] for d in nonvac),
        'sanity_theorems': len(sanity_decls),
        'blind_ok': blind_ok,
        'footguns': len(signoffs),
        'footguns_ok': footguns_ok,
        'native': receipt['allow_native_decide'],
        'toolchain': toolchain.strip(),
        'source_files': receipt['source_files'],
    }


# ---------------------------------------------------------------------------
# Tables
# ---------------------------------------------------------------------------

def tex_int(n):
    digits = str(n)
    if len(digits) <= 3:
        return digits
    groups = []
    while digits:
        groups.append(digits[-3:])
        digits = digits[:-3]
    return '{,}'.join(reversed(groups))


def tex_tuple(state):
    return '(' + ',\\allowbreak '.join(
        '(' + ','.join(str(c) for c in p) + ')' for p in state) + ')'


def hand_rows():
    rows, cur = [], rotating_state(2)
    for t in range(period(2)):
        shown = [p[0] for p in cur]
        cells = [f'${t}$'] + [
            '$(' + ', '.join(str(c) for c in p) + ')$' for p in cur]
        cells += ['$' + ', '.join(str(c) for c in shown) + '$',
                  f'${winner_of(cur)}$']
        rows.append(' & '.join(cells) + r' \\')
        cur = war_step(cur)
    assert cur == rotating_state(2)
    cells = [f'${period(2)}$'] + [
        '$(' + ', '.join(str(c) for c in p) + ')$' for p in cur]
    rows.append(' & '.join(cells)
                + r' & \multicolumn{2}{l}{returned to $t=0$} \\')
    return '\n'.join(rows)


def big_rows():
    rows = []
    for k in range(2, K_BIG_TABLE_MAX + 1):
        cells = [k, pentagonal(k), period(k), rotating_count(k),
                 unlabeled(k), labeled(k)]
        rows.append(' & '.join(f'${tex_int(x)}$' for x in cells) + r' \\')
    return '\n'.join(rows)


def period_rows():
    rows = []
    for k in range(2, K_TABLE_MAX + 1):
        growth = '---' if k == 2 else f'${exact_div(period(k), period(k - 1))}$'
        cells = [f'${k}$', f'${tex_int(pentagonal(k))}$',
                 f'${tex_int(period(k))}$', growth]
        rows.append(' & '.join(cells) + r' \\')
    return '\n'.join(rows)


def census_rows(data):
    rows = []
    for n in range(2, N_CENSUS_MAX + 1):
        total, cycles = data[n]
        pers = sorted(set(cycles.values()))
        per = '---' if not pers else ', '.join(f'${p}$' for p in pers)
        rows.append(f'${n}$ & ${tex_int(total)}$ & ${tex_int(len(cycles))}$ '
                    f'& {per} \\\\')
    return '\n'.join(rows)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    e = PaperEmitter()

    # Closed forms.
    for k in range(2, K_TABLE_MAX + 1):
        e.emit(f'C{k}', pentagonal(k), note=f'C({k}) = k(3k-1)/2')
        e.emit(f'P{k}', period(k), note=f'P({k}) = lcm(1..{2 * k - 1})')
        e.check(f'lcm_upper_half_{k}',
                period(k) == math.lcm(*range(k, 2 * k)))
    for k in range(2, K_BIG_TABLE_MAX + 1):
        e.emit(f'R{k}', rotating_count(k), note=f'|R_{k}|')
        e.emit(f'U{k}', unlabeled(k), note=f'U({k})')
        e.emit(f'L{k}', labeled(k), note=f'L({k})')
    e.emit('k_table_max', K_TABLE_MAX,
           note='input_param: largest k in the period table')
    e.emit('k_big_table_max', K_BIG_TABLE_MAX,
           note='input_param: largest k in the count table')
    e.emit_table('values_big', big_rows())
    e.emit_table('values_period', period_rows())
    plateaus = [k for k in range(2, K_TABLE_MAX)
                if period(k) == period(k + 1)]
    e.check('plateaus', plateaus == [7, 10])
    kp = plateaus[0]
    hi = 2 * kp - 1
    e.check('plateau_divides',
            math.lcm(*range(1, hi + 1)) % (2 * kp) == 0
            and math.lcm(*range(1, hi + 1)) % (2 * kp + 1) == 0)
    e.emit('lcm_hi_7', hi, note='upper end 2k - 1 of lcm(1, ..., 2k - 1) '
           'at the first plateau k = 7')
    e.emit('two_k_7', 2 * kp, note='2k at the first plateau k = 7')
    e.emit('two_k_8_minus_1', 2 * (kp + 1) - 1,
           note='2k - 1 at k = 8')
    e.check('plateau_factors', 2 * kp == 2 * 7 and 2 * kp + 1 == 3 * 5)
    e.emit('k_plateau2_lo', plateaus[1], note='second plateau P(k) = P(k + 1)')
    e.emit('k_plateau2_hi', plateaus[1] + 1, note='second plateau upper k')
    for k in (2, 3):
        e.check(f'rotating_count_factorials_{k}',
                rotating_count(k) == math.prod(
                    math.factorial(m) for m in range(k, 2 * k)))
    e.check('labeled_states_k3',
            math.factorial(3) * rotating_count(3) == labeled(3) * period(3))
    e.emit('labeled_states_k3', math.factorial(3) * rotating_count(3),
           note='3! |R_3| labeled threshold cycle states')
    e.emit('states_k3_n11', math.factorial(11) * math.comb(10, 2),
           note='all-active states of War_3(11)')
    e.emit('n_k3_below', pentagonal(3) - 1, note='n = 11 = C(3) - 1')

    # Barnes G coincidence (OEIS A296607 lists G(2n)).
    for k in (2, 3, 4):
        e.check(f'barnes_match_{k}', unlabeled(k) == barnes_g(2 * k))
    e.check('barnes_half_5', 2 * unlabeled(5) == barnes_g(10))
    halves = [k for k in range(2, K_BIG_TABLE_MAX + 1)
              if 2 * unlabeled(k) == barnes_g(2 * k)]
    e.check('barnes_half_only_5', halves == [5])
    e.check('barnes_q_identity', all(
        unlabeled(k) * barnes_q(k)[1] == barnes_q(k)[0] * barnes_g(2 * k)
        for k in range(2, K_PHI_MAX + 1)))
    e.check('barnes_q_small', all(barnes_q(k)[0] == barnes_q(k)[1]
                                  for k in (2, 3, 4))
            and 2 * barnes_q(5)[0] == barnes_q(5)[1])
    e.check('barnes_ratio_factor', all(
        2 * k * (2 * k + 1) < math.factorial(k)
        for k in range(5, K_PHI_MAX + 1)))
    e.check('barnes_q_decreasing', all(
        barnes_q(k + 1)[0] * barnes_q(k)[1]
        < barnes_q(k)[0] * barnes_q(k + 1)[1]
        for k in range(5, K_PHI_MAX)))
    e.emit('barnes_arg_5', 2 * halves[0],
           note='argument 2k of the Barnes value G(2k) at k = 5')

    # Box 1 and the hand trace.
    box_periods = box_run()
    e.check('box_matches_game',
            all(box_rotating(k) == rotating_state(k) for k in K_BOX)
            and box_periods == [period(k) for k in K_BOX])
    for k in K_BOX:
        e.check(f'box_first_return_{k}',
                minimal_period(rotating_state(k), period(k)) == period(k))
    e.emit_table('hand_k2', hand_rows())
    s3 = rotating_state(3)
    e.emit('s3_state', str(s3), tex=tex_tuple(s3),
           note='canonical rotating state of R_3')
    bands3 = place_bands(3)
    for j, band in enumerate(bands3):
        e.emit(f'band3_{j}', str(band),
               tex='\\{' + ','.join(str(c) for c in band) + '\\}',
               note=f'place-{j} band of R_3')
    w3 = []
    cur = s3
    for _ in range(3):
        w3.append(winner_of(cur))
        cur = war_step(cur)
    e.check('k3_winners', w3 == [0, 2, 1])
    e.check('k3_return', first_return(s3, period(3)) == period(3))

    # Exhaustive census, decreasing putback.
    k2 = {n: census(2, n) for n in range(2, N_CENSUS_MAX + 1)}
    e.emit_table('census_k2', census_rows(k2))
    for n in range(2, N_CENSUS_MAX + 1):
        total, cycles = k2[n]
        e.emit(f'k2_total_{n}', total, note=f'all-active states, k=2, n={n}')
        e.emit(f'k2_cyc_{n}', len(cycles), note=f'cycle states, k=2, n={n}')
    e.check('k2_none_below', all(not k2[n][1] for n in (2, 3, 4)))
    e.check('k2_none_6', not k2[6][1])
    cyc5 = k2[5][1]
    e.check('k2_n5_period', set(cyc5.values()) == {period(2)})
    e.check('k2_n5_rotating', all(is_rotating(s) for s in cyc5))
    canon5 = {seat_sort(s) for s in cyc5}
    e.emit('k2_canon_5', len(canon5), note='canonical states at k=2, n=5')
    e.check('k2_n5_counts',
            len(canon5) == rotating_count(2)
            and exact_div(len(cyc5), period(2)) == labeled(2)
            and exact_div(len(canon5), period(2)) == unlabeled(2))
    per7 = set(k2[7][1].values())
    e.check('k2_n7_period', len(per7) == 1)
    e.emit('k2_per_7', per7.pop(), note='common period at k=2, n=7')
    e.check('k2_n5_n7_exist', bool(cyc5) and bool(k2[7][1]))

    below = {}
    grand = 0
    for k in range(3, K_CENSUS_MAX + 1):
        tot, cyc = 0, 0
        for n in range(k, N_CENSUS_MAX + 1):
            assert n < pentagonal(k)
            t, c = census(k, n)
            tot, cyc = tot + t, cyc + len(c)
        e.check(f'below_ck_none_{k}', cyc == 0)
        below[k] = tot
        grand += tot
        e.emit(f'below_total_{k}', tot,
               note=f'all-active states, k={k}, n={k} to {N_CENSUS_MAX}')
    e.emit('below_total', grand, note='all-active states, k=3..6')
    e.emit('n_census_max', N_CENSUS_MAX,
           note='input_param: largest deck in the below-C(k) census')

    # Exhaustive census, increasing putback.
    inc2 = {n: census(2, n, decreasing=False) for n in range(2, 4)}
    inc3 = {n: census(3, n, decreasing=False) for n in range(3, 7)}
    e.check('inc_k2_min', not inc2[2][1] and bool(inc2[3][1]))
    e.check('inc_k3_min',
            all(not inc3[n][1] for n in (3, 4, 5)) and bool(inc3[6][1]))
    w2 = ((1, 2), (3,))
    w3i = ((1, 2, 4), (3, 5), (6,))
    p2 = first_return(w2, 12, decreasing=False)
    p3 = first_return(w3i, 12, decreasing=False)
    e.check('inc_witnesses', p2 == 2 and p3 == 6
            and w2 in inc2[3][1] and w3i in inc3[6][1])
    e.check('inc_below_ck', 3 < pentagonal(2) and 6 < pentagonal(3))
    e.check('inc_band_witnesses', band_state(2) == w2 and band_state(3) == w3i)
    e.check('inc_band_family', all(band_cycle_ok(k)
                                   for k in range(2, K_INC_MAX + 1)))
    e.check('inc_min_triangular', 3 == exact_div(2 * 3, 2)
            and 6 == exact_div(3 * 4, 2))
    e.emit('inc_k_max', K_INC_MAX,
           note='input_param: largest k for the increasing-putback family')

    # Direct first returns and pile lengths of rotating states.
    for k in range(2, K_FIRST_RETURN_MAX + 1):
        st = rotating_state(k)
        cur, ok = st, True
        for t in range(1, period(k) + 1):
            cur = war_step(cur)
            if not all(k <= len(p) < 2 * k for p in cur):
                ok = False
            if cur == st and t < period(k):
                ok = False
        e.check(f'first_return_{k}', ok and cur == st)
    e.emit('k_first_return_max', K_FIRST_RETURN_MAX,
           note='input_param: largest k simulated to first return')

    # Block slot permutation Phi.
    e.check('phi_sweep', all(phi_ok(k) for k in range(2, K_PHI_MAX + 1)))
    e.emit('phi_k_lo', 2, note='input_param: smallest k in the Phi sweep')
    e.emit('phi_k_max', K_PHI_MAX,
           note='input_param: largest k in the Phi sweep')
    for k in (3, 4):
        by = phi_cycles(k)
        e.check(f'phi_fig_{k}', sorted(set(x for v in by.values()
                                            for x in v))
                == sorted(set(exact_div(k + j, math.gcd(k, j))
                              for j in range(k))))

    # Full R_3 orbit partition.
    pool, orbits, sizes = r3_orbits()
    e.check('r3_orbits', pool == rotating_count(3)
            and orbits == unlabeled(3) and sizes == {period(3)})

    # Proposition 12 and 13 replays.
    two = ((5, 3), (2, 4, 1))
    for k in (3, 4, 5, 6):
        st = two + ((),) * (k - 2)
        cur, ok = st, True
        for t in range(1, 7):
            cur = war_step(cur)
            if sum(1 for p in cur if p) != 2:
                ok = False
            if cur == st and t < 6:
                ok = False
        e.check(f'prop12_{k}', ok and cur == st)
    p13 = ((1,), (2, 3, 4), (5,))
    t1 = war_step(p13)
    t3 = war_step(war_step(t1))
    e.check('prop13', t1 == ((), (3, 4), (5, 2, 1))
            and t3 == ((), (4, 2), (1, 5, 3))
            and minimal_period(t3, 12) == 6)

    # Lean 4 library counts.
    lc = lean_counts()
    e.check('lean_digests', lc['ok_digests'])
    e.check('lean_axioms', lc['axiom_decls'] and lc['nonstandard'] == 0
            and lc['native'] is False)
    e.check('lean_decls', lc['decls'] == lc['receipt_decls']
            and lc['decls'] >= lc['claims'])
    e.check('lean_sanity', lc['sanity_theorems']
            == lc['nonvacuous'] + lc['positive'] + lc['negative'])
    e.check('lean_sanity_parsed', lc['sanity_matches_receipt'])
    e.check('lean_witness_targets', set(lc['witness_targets'])
            <= {d.split('.')[-1] for d in lc['decl_names']})
    e.check('lean_toolchain', lc['toolchain'].endswith('v4.35.0'))
    e.check('lean_blind', lc['blind_ok'])
    e.check('lean_footguns', lc['footguns_ok'])
    e.emit_ratio('main_lean', lc['main_exact'], lc['main'],
                 note='main results exact in Lean')
    e.emit_ratio('all_lean', lc['exact'], lc['claims'],
                 note='all proved claims exact in Lean')
    e.emit('lean_main', lc['main'], note='main results')
    e.emit('lean_claims', lc['claims'], note='proved claims')
    e.emit('lean_decls', lc['decls'],
           note='audited public declarations in Verify')
    e.emit('lean_secondary', lc['claims'] - lc['main'],
           note='secondary results')
    e.emit('lean_nonvacuous', lc['nonvacuous'],
           note='hypothesis-satisfiability witnesses')
    e.emit('lean_positive', lc['positive'], note='positive sanity tests')
    e.emit('lean_negative', lc['negative'], note='negative mutant tests')
    e.emit('lean_footguns', lc['footguns'], note='arithmetic sign-offs')
    e.emit('lean_source_files', lc['source_files'], note='Lean source files')

    e.save()


if __name__ == '__main__':
    main()
