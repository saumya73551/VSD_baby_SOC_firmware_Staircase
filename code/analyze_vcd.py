import sys, statistics
tok = open(sys.argv[1]).read().split()
i = tok.index('$timescale')
ts = ''.join(tok[i+1:tok.index('$end', i)])
num = int(''.join(c for c in ts if c.isdigit()))
unit = ''.join(c for c in ts if c.isalpha())
to_ns = num * {'s':1,'ms':1e-3,'us':1e-6,'ns':1e-9,'ps':1e-12,'fs':1e-15}[unit] * 1e9
ids, j = {}, 0
while tok[j] != '$enddefinitions':
    if tok[j] == '$var':
        ids.setdefault(tok[j+4], tok[j+3])   # first occurrence of each signal name, any depth
    j += 1
clk_id, dac_id = ids['CLK'], ids['RV_TO_DAC']
j += 1
now, clk_prev, last = 0, '0', None
rises, dac = [], []
while j < len(tok):
    t = tok[j]
    if t[0] == '#' and t[1:].isdigit():
        now = int(t[1:])
    elif t[0] in 'bBrR':
        if t[0] in 'bB' and tok[j+1] == dac_id and 'x' not in t.lower() and 'z' not in t.lower():
            val = int(t[1:], 2)
            if val != last:
                dac.append((now*to_ns, val)); last = val
        j += 1
    elif t[0] in '01xzXZ' and len(t) > 1:
        if t[1:] == clk_id:
            if t[0] == '1' and clk_prev == '0': rises.append(now*to_ns)
            clk_prev = t[0]
    j += 1
Tclk = statistics.median([rises[k+1]-rises[k] for k in range(len(rises)-1)])
print("T_clk (median) = %.3f ns  (%.2f MHz)" % (Tclk, 1000/Tclk))
print("\nfirst 20 changes of RV_TO_DAC:")
prev = None
for t, v in dac[:20]:
    dt = "" if prev is None else "  dt=%.1f ns = %.1f clk" % (t-prev, (t-prev)/Tclk)
    print("%11.1f ns  code=%4d  V=%.3f%s" % (t, v, v/1023.0, dt))
    prev = t
print("\nlevels seen:", sorted(set(v for _, v in dac)))
holds = [dac[k+1][0]-dac[k][0] for k in range(len(dac)-1) if dac[k+1][1] == dac[k][1]+64]
if holds:
    print("hold per step: min %.1f  median %.1f  max %.1f ns = %.1f clk (median)" %
          (min(holds), statistics.median(holds), max(holds), statistics.median(holds)/Tclk))
tops = [dac[k+1][0]-dac[k][0] for k in range(len(dac)-1) if dac[k][1] == 960]
print("hold at top level 960: %s ns" % ["%.1f" % x for x in tops[:3]])
zeros = [dac[k][0] for k in range(1, len(dac)) if dac[k][1] == 0 and dac[k-1][1] != 0]
per = [zeros[k+1]-zeros[k] for k in range(len(zeros)-1)]
print("restarts found:", len(zeros))
if per:
    print("period: median %.1f ns = %.1f us = %.0f clk" %
          (statistics.median(per), statistics.median(per)/1000, statistics.median(per)/Tclk))
