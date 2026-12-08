import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
tok = open(sys.argv[1]).read().split()
i = tok.index('$timescale')
ts = ''.join(tok[i+1:tok.index('$end', i)])
num = int(''.join(c for c in ts if c.isdigit()))
unit = ''.join(c for c in ts if c.isalpha())
to_us = num * {'s':1,'ms':1e-3,'us':1e-6,'ns':1e-9,'ps':1e-12,'fs':1e-15}[unit] * 1e6
ids, j = {}, 0
while tok[j] != '$enddefinitions':
    if tok[j] == '$var':
        ids.setdefault(tok[j+4], tok[j+3])
    j += 1
dac_id = ids['RV_TO_DAC']
j += 1
now, t, v = 0, [], []
while j < len(tok):
    x = tok[j]
    if x[0] == '#' and x[1:].isdigit():
        now = int(x[1:])
    elif x[0] in 'bBrR':
        if x[0] in 'bB' and tok[j+1] == dac_id and 'x' not in x.lower() and 'z' not in x.lower():
            t.append(now*to_us); v.append(int(x[1:], 2)/1023.0*3.3)
        j += 1
    j += 1
fig, ax = plt.subplots(figsize=(11, 4))
ax.step(t, v, where='post')
ax.set_xlim(0, 100)
ax.set_xlabel('time (us)')
ax.set_ylabel('DAC voltage (V) = code/1023 x 3.3')
ax.set_title('16-level staircase: 0 to 3.097 V, 0.206 V per step, period about 48.3 us')
ax.grid(True)
plt.tight_layout()
plt.savefig(sys.argv[2], dpi=150)
print('saved', sys.argv[2])
