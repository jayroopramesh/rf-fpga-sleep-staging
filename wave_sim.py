"""Waveform figure of the verified RF-HW RTL (Icarus Verilog VCD): clock, reset, per-tree votes and the majority output."""
import os, pickle, subprocess, re
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
import numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import export_and_sim as E
N = 24
SIM = E.SIM
d = pickle.load(open(os.path.join(E.HERE, 'results', '5class_rf_hw_fold0_model.pkl'), 'rb'))
rf, feats, te = d['model'], d['feats'], d['test_idx']
pick = np.sort(np.random.default_rng(0).choice(te, E.N_TEST, replace=False))[:N]
df = pd.read_csv(E.CSV, usecols=feats + ['Stage_Label'], engine='pyarrow')
X = df[feats].to_numpy(np.float32)[pick]; y = df.Stage_Label.to_numpy().astype(int)[pick]
forest = [E.tree_levels(e) for e in rf.estimators_]
Xe = [[int(v) for v in E.fx(r)] + [0] * (E.NSLOT - len(feats)) for r in X]
ref = E.hw_reference(forest, Xe)
open(os.path.join(SIM, 'vectors_wave.bin'), 'w').write('\n'.join(''.join(f'{v:058b}' for v in r) for r in Xe) + '\n')
votes = ', '.join(f'tb.dut.class_number{i}' for i in range(1, 11))
open(os.path.join(SIM, 'tb_wave.v'), 'w').write(f'''`timescale 1ns/1ps
module tb;
  reg clk = 0, reset = 0; reg [1507:0] Data = 0; wire [2:0] class_label; reg [7:0] epoch = 8'hFF;
  reg [1507:0] vecs [0:{N-1}]; integer i;
  RandomForest dut(.Data(Data), .clk(clk), .reset(reset), .class_label(class_label));
  always #4.35 clk = ~clk;
  initial begin
    $readmemb("vectors_wave.bin", vecs); $dumpfile("wave.vcd");
    $dumpvars(0, tb.clk, tb.reset, tb.epoch, tb.class_label, {votes});
    #6 reset = 1;
    for (i = 0; i < {N + 14}; i = i + 1) begin
      @(negedge clk); Data = (i < {N}) ? vecs[i] : 1508'b0; epoch = (i < {N}) ? i : 8'hFF;
    end
    $finish;
  end
endmodule
''')
cmd = ('apt-get -qq update >/dev/null && apt-get -qq install -y iverilog >/dev/null 2>&1 && cd /w && '
       'iverilog -g2005 -o simw tb_wave.v RandomForest.v Tree.v TreeLevel.v ClassCounter.v MajorityVote.v Memory_sim.v && vvp -n simw >/dev/null')
r = subprocess.run(['docker', 'run', '--rm', '-v', f'{SIM}:/w', 'debian:stable-slim', 'sh', '-c', cmd], capture_output=True, text=True)
assert r.returncode == 0, r.stderr[-1500:]
# --- minimal VCD parser ---
ids, sig, t, body = {}, {}, 0, False
for line in open(os.path.join(SIM, 'wave.vcd')):
    p = line.split()
    if not p: continue
    if p[0] == '$var': ids[p[3]] = p[4]; sig[p[4]] = []; continue
    if p[0] == '$enddefinitions': body = True; continue
    if not body or p[0].startswith('$'): continue
    if p[0].startswith('#'): t = int(p[0][1:])
    elif p[0][0] in '01xz' and len(p) == 1: sig[ids[p[0][1:]]].append((t, p[0][0]))
    elif p[0][0] == 'b': sig[ids[p[1]]].append((t, p[0][1:]))
def val(name, tt):
    v = 'x'
    for ti, vi in sig[name]:
        if ti <= tt: v = vi
        else: break
    return v
period = 8700  # ps
edges = [ti for ti, v in sig['clk'] if v == '1']
cyc = edges[:N + 13]
def num(v): return int(v, 2) if set(v) <= {'0', '1'} else None
STAGE = {1: 'W', 2: 'N1', 3: 'N2', 4: 'N3', 5: 'REM'}
out = [num(val('class_label', e + 1000)) for e in cyc]
ep = [num(val('epoch', e + 1000)) for e in cyc]
tv = [[num(val(f'class_number{i}', e + 1000)) for e in cyc] for i in range(1, 11)]
lat = next(L for L in range(5, 20) if [out[k + L] for k in range(8)] == list(ref[:8]))
c0 = ep.index(0)  # cycle index at which epoch 0 is captured by the input register
lat_eff = lat - c0
fig, ax = plt.subplots(figsize=(7.16, 3.6), dpi=600)
rows = ['clk', 'input epoch'] + [f'tree {i} vote' for i in range(1, 11)] + ['RF output']
for k, e in enumerate(cyc):
    x0 = k
    ax.plot([x0, x0 + .5, x0 + .5, x0 + 1], [len(rows) - .7] * 2 + [len(rows) - 1.3] * 2, color='k', lw=.6) if False else None
for r_i, name in enumerate(rows):
    yrow = len(rows) - 1 - r_i
    ax.text(-0.4, yrow, name, ha='right', va='center', fontsize=6.5)
    for k in range(len(cyc)):
        if name == 'clk':
            ax.plot([k, k, k + .5, k + .5, k + 1], [yrow - .3, yrow + .3, yrow + .3, yrow - .3, yrow - .3], color='k', lw=.5)
            continue
        v = ep[k] if name == 'input epoch' else (out[k] if name == 'RF output' else tv[int(name.split()[1]) - 1][k])
        valid_from = c0 + (10 if name.startswith('tree') else lat_eff) if name != 'input epoch' else 0
        lab = ('' if v in (None, 255) else str(v)) if name == 'input epoch' else (STAGE.get(v, '') if k >= valid_from else '')
        col = '#dbe8f5' if name != 'RF output' else '#ffe08a'
        if lab:
            ax.add_patch(plt.Rectangle((k + .04, yrow - .32), .92, .64, color=col, lw=0))
            ax.text(k + .5, yrow, lab, ha='center', va='center', fontsize=5)
ax.annotate('', xy=(c0 + lat_eff + .5, -.55), xytext=(c0 + .5, -.55), arrowprops=dict(arrowstyle='<->', lw=.5))
ax.text(c0 + lat_eff / 2 + .5, -.75, f'{lat_eff}-cycle latency (epoch 0)', ha='center', va='top', fontsize=6)
ax.set_xlim(-0.2, len(cyc)); ax.set_ylim(-1.3, len(rows) - .4); ax.axis('off')

fig.tight_layout(); fig.savefig(os.path.join(E.HERE, 'results', 'figures', 'rtl_waveform.pdf')); fig.savefig(os.path.join(E.HERE, 'results', 'figures', 'rtl_waveform.png'))
agree = np.mean([out[k + lat] == ref[k] for k in range(N)])
print('latency from capture', lat_eff, 'agreement', agree, 'outputs', [STAGE.get(out[k + lat]) for k in range(N)], 'labels', [STAGE[v + 1] for v in y])
