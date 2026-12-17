"""Run beside execution.py with python normalized_replay.py. Standard library only."""
import csv
import hashlib
import json
import os
import sys
from bisect import bisect_right
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from statistics import median, fmean
import execution as sim
import market_depth as md

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'results' / 'normalized'
DAYS = '20261123 20261124 20261125 20261127 20261130 20261201 20261202 20261203 20261204'.split()
TICKERS = ('GOOG','MSFT')
RATIOS = (25,50,100,150,200,300)
LABELS = ['1000 shares'] + [f'{r}%' for r in RATIOS]
POLICIES = ('buy_now_retries','split')
PENALTIES = (0,5,20,35)
DELAY = 50
LIMIT = 10000

def bounds(day):
    date = datetime.strptime(day,'%Y%m%d').replace(tzinfo=timezone.utc)
    start = int(date.replace(hour=14,minute=30).timestamp()*1000)
    end = int(date.replace(hour=18 if day=='20261127' else 21).timestamp()*1000)
    return start,end

def path_for(day,ticker):
    return ROOT / (('MSFT ' if ticker=='MSFT' else '')+f'xnas-itch-{day}.mbp-10.csv')

def fingerprint(day):
    h = hashlib.sha256()
    for module in (__file__, sim.__file__, md.__file__):
        h.update(Path(module).read_bytes())
    for ticker in TICKERS:
        file = path_for(day,ticker)
        st = file.stat()
        h.update(f'{file.name}:{st.st_size}:{st.st_mtime_ns}'.encode())
    return h.hexdigest()

def windows(quotes,start,end):
    # Keep only one 10 s interval. An event on the boundary belongs to
    # the ending window. The last such event is visible at the next arrival.
    it = iter(quotes)
    q = next(it,None)
    last = None
    for a in range(start+LIMIT,end-LIMIT,LIMIT):
        while q is not None and q.time_ms <= a:
            last,q = q,next(it,None)
        states = [] if last is None else [last]
        deadline = a+LIMIT
        while q is not None and q.time_ms <= deadline:
            states.append(q)
            last,q = q,next(it,None)
        if last is None or last.time_ms < deadline and q is None:
            break
        if states and states[0].time_ms <= a and all(x.valid for x in states):
            times = [x.time_ms for x in states]
            offsets = (0,DELAY,(LIMIT+DELAY)//2,LIMIT)
            books = [states[bisect_right(times,a+t)-1] for t in offsets]
            yield a, [sim.Quote(a+t,b.bid,b.asks) for t,b in zip(offsets,books)]
    for _ in it:
        pass

def scan(day,ticker):
    path = path_for(day,ticker)
    start,end = bounds(day)
    with path.open(encoding='utf-8-sig',newline='') as f:
        row = next(csv.DictReader(f))
        if row.get('symbol') != ticker:
            raise ValueError(f'Check symbol in {path.name}')
    counts = [0]
    def checked():
        prev = -1
        for q in md.read_mbp10(path,sim.Quote):
            if not start <= q.time_ms <= end or q.time_ms < prev:
                raise ValueError(f'Check session date, hours and timestamp order: {path.name}')
            prev = q.time_ms
            counts[0] += 1
            if counts[0] % 1000000 == 0:
                print(day,ticker,counts[0],'quotes read',flush=True)
            yield q
    print('Reading',path.name,flush=True)
    books = dict(windows(checked(),start,end))
    if not books:
        raise ValueError(f'No eligible windows: {path.name}')
    return books,counts[0]

def outcomes(books):
    depth = sum(n for _,n in books[0].asks)
    # Round to the nearest whole share, ties up. Use original depth in both scenarios.
    sizes = [1000]+[max(1,(depth*r+50)//100) for r in RATIOS]
    result = {}
    for pct in (100,50):
        # Only the two fixed schedules use this compressed book.
        # Their only inputs are arrival and the three execution snapshots.
        rows = sim.replay(books,sorted(set(sizes)),LIMIT,DELAY,1,pct)
        indexed = {(r['policy'],r['size']):r for r in rows if r['policy'] in POLICIES}
        for label,n in zip(LABELS,sizes):
            for policy in POLICIES:
                r = indexed[policy,n]
                result[label,pct,policy] = (n,r['unfilled'],r['completion_ms'],r['marked_cost_bps'])
    return result

def aggregate(values):
    sizes,left,times,cost = zip(*values)
    complete = [t for t in times if t is not None]
    fraction = fmean(u/n for u,n in zip(left,sizes))
    return dict(windows=len(values),median_order_shares=median(sizes),complete=len(complete),
                completion_pct=100*len(complete)/len(values),mean_remaining=fmean(left),
                mean_remaining_pct=100*fraction,share_fill_pct=100*(1-sum(left)/sum(sizes)),
                p95_ms=sim.percentile(complete,.95),
                **{f'cost_{p}_bps':fmean(cost)+p*fraction for p in PENALTIES})

def interval(arrivals,changes):
    blocks = defaultdict(list)
    for a,v in zip(arrivals,changes):
        blocks[a//300000].append(v)
    ci = sim.block_interval([(sum(v),len(v)) for v in blocks.values()])
    return ci or (None,None)

def summarize(books,arrivals):
    groups = defaultdict(list)
    for a in arrivals:
        for key,value in outcomes(books[a]).items():
            groups[key].append(value)
    metrics = {k:aggregate(v) for k,v in groups.items()}
    gaps = {}
    for label in LABELS:
        diffs = {}
        for pct in (100,50):
            r,s = [groups[label,pct,k] for k in POLICIES]
            diffs[pct] = [100*(int(x[1]==0)-int(y[1]==0)) for x,y in zip(r,s)]
        change = [h-f for h,f in zip(diffs[50],diffs[100])]
        lo,hi = interval(arrivals,change)
        gaps[label] = dict(full_gap_pp=fmean(diffs[100]),half_gap_pp=fmean(diffs[50]),
                           change_pp=fmean(change),low_pp=lo,high_pp=hi)
    return [dict(size_rule=k[0],depth_pct=k[1],policy=k[2],**v) for k,v in metrics.items()],gaps

def atomic(path,text):
    temp=path.with_suffix('.tmp')
    temp.write_text(text,encoding='utf-8')
    temp.replace(path)

def session(day,signature):
    inputs = {t:scan(day,t) for t in TICKERS}
    matches = sorted(set(inputs['GOOG'][0]) & set(inputs['MSFT'][0]))
    if not matches:
        raise ValueError(f'{day}: no overlapping valid windows')
    start,end = bounds(day)
    stats = {}
    for ticker,(books,quotes) in inputs.items():
        metrics,gaps = summarize(books,matches)
        stats[ticker] = dict(quotes=quotes,eligible=len(books),metrics=metrics,gaps=gaps)
    if fingerprint(day)!=signature:
        raise RuntimeError('Inputs changed during run. Run again.')
    record = dict(day=day,signature=signature,scheduled=(end-start)//LIMIT-2,
                  matched=len(matches),stocks=stats)
    atomic(OUT/f'{day}.json',json.dumps(record,indent=2,allow_nan=False))
    return record

def write_csv(name,rows):
    tmp=OUT/(name+'.tmp')
    with tmp.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        for r in rows:
            w.writerow({k:round(v,6) if isinstance(v,float) else v for k,v in r.items()})
    tmp.replace(OUT/name)

def report(records):
    metrics=[]; gaps=[]
    for rec in records:
        for t,stock in rec['stocks'].items():
            base=dict(day=rec['day'],ticker=t,scheduled=rec['scheduled'],eligible=stock['eligible'],
                      matched=rec['matched'],quotes=stock['quotes'])
            metrics.extend(dict(**base,**m) for m in stock['metrics'])
            gaps.extend(dict(**base,size_rule=k,**v) for k,v in stock['gaps'].items())
    write_csv('metrics.csv',metrics)
    write_csv('depth_effects.csv',gaps)
    n=sum(r['matched'] for r in records)
    total=sum(r['scheduled'] for r in records)
    lines=['# Does relative order size change the result?', '',
           f'{len(records)} dates, {n:,} of {total:,} scheduled windows matched ({100*n/total:.2f}%).',
           'Each date has equal weight below. Gaps are retries minus splitting in percentage points. '
           'Change is half depth minus full depth. Positive changes mean the retries lead grew.', '',
           'Order size       GOOG change    MSFT change    GOOG up and MSFT down']
    lines.insert(-1,'```text')
    for k in LABELS:
        g,m=[[r['change_pp'] for r in gaps if r['size_rule']==k and r['ticker']==t] for t in TICKERS]
        lines.append(f'{k:<16} {fmean(g):>+9.2f}      {fmean(m):>+9.2f}         {sum(x>0>y for x,y in zip(g,m))}/{len(g)} dates')
    lines.extend(['```','','The last column counts dates with the original directional pattern. '
                  'A smaller difference at matched ratios is descriptive evidence only. '
                  'The 1,000-share control uses the same common windows as the ratio tests.', '',
                  '## Daily averages by stock and scenario','',
                  'Completion is the percentage of whole orders filled. Cost is retries minus split in bps. '
                  'Negative costs favor retries. The penalty applies to the remaining fraction of each order.','',
                  '| Stock | Size | Depth | Retry completion | Split completion | Gap (pp) | Cost 0 | Cost 5 | Cost 20 | Cost 35 |',
                  '|---|---|---:|---:|---:|---:|---:|---:|---:|---:|'])
    for t in TICKERS:
        for k in LABELS:
            for pct in (100,50):
                sub=[r for r in metrics if (r['ticker'],r['size_rule'],r['depth_pct'])==(t,k,pct)]
                def pair(field):
                    return [fmean(r[field] for r in sub if r['policy']==p) for p in POLICIES]
                x,y=pair('completion_pct')
                costs=[a-b for a,b in (pair(f'cost_{p}_bps') for p in PENALTIES)]
                lines.append(f'| {t} | {k} | {pct}% | {x:.2f}% | {y:.2f}% | {x-y:+.2f} | '+' | '.join(f'{v:+.3f}' for v in costs)+' |')
    lines.extend(['','## Method and coverage','',
        'Size is a percentage of the ten displayed ask levels at arrival, rounded to the nearest share (ties up, minimum one). '
        'Size stays fixed across policies and depth assumptions. Each policy attempts purchases at 50, 5,025 and 10,000 ms. '
        'No added fees. This is a historical simulation. The ratios were chosen after inspecting these stocks.',
        '', 'The UTC grid excludes the open and windows ending at the close. Both stocks must have valid books throughout '
        'the window and data through its deadline. There is no one-second freshness cutoff in this replay. '
        'Counts can differ from the snapshot audit and the original single-stock runs.','',
        '| Date | Scheduled | GOOG valid | MSFT valid | Matched |','|---|---:|---:|---:|---:|'])
    for r in records:
        lines.append(f"| {r['day']} | {r['scheduled']} | {r['stocks']['GOOG']['eligible']} | {r['stocks']['MSFT']['eligible']} | {r['matched']} |")
    lines.extend(['','[Daily metrics](metrics.csv) include mean shares left, mean remaining percentage, aggregate share fill and P95 time in ms among completed orders (blank when none completed). '
                  '[Depth effects](depth_effects.csv) include per-stock 95% intervals for the change from paired five-minute blocks within each date. '
                  'They do not test differences between stocks. No multiple-testing correction.'])
    atomic(OUT/'report.md','\n'.join(lines)+'\n')
    print('\n'.join(lines[:14]),flush=True)

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    if hasattr(sys.stdout,'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    missing=[path_for(d,t).name for d in DAYS for t in TICKERS if not path_for(d,t).is_file()]
    if missing:
        raise SystemExit('Missing beside normalized_replay.py:\n'+'\n'.join(missing))
    done = {}
    jobs = {}
    with ProcessPoolExecutor(max_workers=2) as pool:
        for day in DAYS:
            file=OUT/f'{day}.json'
            sig=fingerprint(day)
            if file.exists():
                saved=json.loads(file.read_text(encoding='utf-8'))
                if saved['signature']==sig:
                    done[day]=saved
                    print('Reusing',day)
                    continue
            jobs[day]=pool.submit(session,day,sig)
        for day,job in jobs.items():
            done[day]=job.result()
            print('Saved',day,done[day]['matched'],'paired windows',flush=True)
    report([done[d] for d in DAYS])
    print('DONE - results/normalized/report.md')

if __name__=='__main__':
    main()
