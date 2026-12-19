"""Read-only (H-OPS-155/157/158). November 2026, venue books (execution_mode broker_paper).
1. WASH_REJECT_POST_BARRIER count, 11-02..11-30, by arm and date (execution.constraint; executor._classify_rejection).
2. Realized collision rate. Denominator: order-sending cycles = cycles in which at least one venue book
   submitted an order. Contended = same ticker, opposite broker sides (BUY/COVER vs SELL/SHORT), different
   venue books, same cycle. Before 57c8fd84f (11-06..11-13): decision-log reconstruction only. From it
   (first governed cycle 20261116T143237Z, 11-16..11-30): BARRIER_DELAYED tags, cross-checked by the same
   reconstruction. Run from the repository root: python -I <this file>"""
import json, glob, os, collections
rows = orders = 0; wash = collections.Counter(); anywash = collections.Counter()
cyc = collections.defaultdict(list); tagged = collections.Counter(); sessions = collections.defaultdict(set)
for f in sorted(glob.glob('data/trades/*_2026-11.jsonl')):
    k = os.path.basename(f)[:-14]
    for l in open(f, encoding='utf-8'):
        x = json.loads(l)
        if not ('2026-11-02' <= x['date'] <= '2026-11-30'): continue
        rows += 1
        for e in x.get('executions') or []:
            if e.get('constraint') == 'WASH_REJECT_POST_BARRIER': wash[(k, x['date'])] += 1
            if e.get('constraint') in ('WASH_REJECT_POST_BARRIER', 'WASH_TRADE_BLOCK') or 'wash-trade' in str(e.get('error')).lower():
                anywash[(k, x['date'], e.get('constraint'))] += 1
            if x.get('execution_mode') != 'broker_paper' or not e.get('broker_order'): continue
            orders += 1
            if e.get('barrier_tag'): tagged[(x['date'], x['cycle_id'], k, e['ticker'])] += 1
            if e['side'] in ('BUY', 'SELL', 'SHORT', 'COVER'):
                cid = x.get('cycle_id') or x['timestamp'][:16]
                cyc[(x['date'], cid)].append((k, e['ticker'], 'buy' if e['side'] in ('BUY', 'COVER') else 'sell'))
                sessions[x['date']].add(cid)
print('1. rows', rows, 'venue orders', orders, 'WASH_REJECT_POST_BARRIER', sum(wash.values()), dict(wash), 'any wash rejection', dict(anywash))
for lo, hi, lab in (('2026-11-06', '2026-11-13', 'reconstruction, before 57c8fd84f'), ('2026-11-16', '2026-11-30', 'BARRIER_DELAYED, from 57c8fd84f')):
    C = [c for c in cyc if lo <= c[0] <= hi]; cont = []
    for c in C:
        by = collections.defaultdict(set)
        for b, t, s in cyc[c]: by[t].add((b, s))
        cont += [(c, t) for t, v in by.items() if len({s for _, s in v}) > 1 and len({b for b, _ in v}) > 1]
    tg = [t for t in tagged if lo <= t[0] <= hi]
    print('2.', lab, '| sessions', len({c[0] for c in C}), '| order-sending cycles', len(C), '| contended (reconstruction)', len(cont), '| BARRIER_DELAYED tags', len(tg))
