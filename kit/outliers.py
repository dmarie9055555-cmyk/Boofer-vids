"""Boofer Radar: our own free outlier finder. No account, no credits.
Usage: python3 kit/outliers.py studies/list.tsv
Each line: channel <TAB> views <TAB> age <TAB> length <TAB> title <TAB> idea type (optional; adds a table of which idea types win)     (views like 9.5M, 567K, 1,234; age like 11h, 3d, 2w, 1mo, 1y; age and length may be -)
The Shorts tab hides ages: leave out the newest few videos of a daily channel, or read the age on the video's page.
Prints, per channel: typical views, winners (2x typical or more) and BREAKOUTS (5x or more), flops (a third or less), and which hit and flop to read next.
Videos under 2 days old are still growing: they can count as hits, never as flops, and are left out of the typical number."""
import sys,re,statistics as st
def num(s):
    s=s.replace(',','').strip().upper();m=re.match(r'([\d.]+)\s*([KMB]?)',s);return float(m[1])*{'':1,'K':1e3,'M':1e6,'B':1e9}[m[2]]
def days(s):
    if s.strip() in('','-'):return 30
    m=re.match(r'\s*([\d.]+)\s*(mo|min|m|h|d|w|y)',s.lower());return float(m[1])*{'min':0,'m':0,'h':1/24,'d':1,'w':7,'mo':30,'y':365}[m[2]]
def sh(v):return f'{v/1e6:.1f}M' if v>=1e6 else f'{v/1e3:.0f}K' if v>=1e3 else f'{v:.0f}'
C={}
for i,l in enumerate(open(sys.argv[1],encoding='utf-8'),1):
    if not l.strip() or l[0]=='#':continue
    p=l.rstrip('\n').split('\t')
    if len(p)<5:sys.exit(f'Line {i}: needs 5 tab-separated parts, has {len(p)}')
    C.setdefault(p[0].strip(),[]).append((num(p[1]),days(p[2]),p[3].strip(),p[4].strip(),p[5].strip() if len(p)>5 else ''))
A=[];Y={}
for c,v in C.items():
    old=[x[0] for x in v if x[1]>=2]
    if len(old)<5:print(f'\n## {c}: only {len(old)} videos older than 2 days, too few to judge');continue
    t=st.median(old);H=sorted((x for x in v if x[0]>=2*t),reverse=True);F=sorted(x for x in v if x[1]>=2 and x[0]<=t/3)
    print(f'\n## {c}: typical {sh(t)} ({len(v)} videos)')
    for x in v:
        if x[4] and x[1]>=2:Y.setdefault(x[4],[]).append((x[0]/t,c,x[3]))
    for n,L in(('HIT',H[:5]),('FLOP',F[:5])):
        for a in L:print(f'{"BREAKOUT" if n=="HIT" and a[0]>=5*t else n}\t{sh(a[0])}\t{a[0]/t:.1f}x\t{sh(a[0]/max(a[1],.5))}/day\t{a[2]}\t{a[3]}')
    if H and F:print(f'READ BOTH: "{H[0][3]}" against "{F[0][3]}"')
    A+=[(a[0]/t,a[0],c,a[3]) for a in H]
print('\n# Biggest outliers of all');[print(f'{x:.1f}x\t{sh(v)}\t{c}\t{t}') for x,v,c,t in sorted(A,reverse=True)[:10]]

if Y:
    print('\n# Idea types: typical score, share that reached 2x, best one (types with few videos prove little)')
    for k,q in sorted(Y.items(),key=lambda z:-st.median([a[0] for a in z[1]])):
        b=max(q);print(f'{k}\t{len(q)} videos\ttypical {st.median([a[0] for a in q]):.1f}x\t{sum(a[0]>=2 for a in q)}/{len(q)} winners\tbest {b[0]:.1f}x {b[1]}: {b[2]}')
