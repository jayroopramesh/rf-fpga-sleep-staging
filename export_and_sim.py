"""Export the subject-level hardware RF (5-class, fold 0) to the FPGA ROM format and verify it in RTL simulation.

Encoding (matches TreeLevel.v / Tree.v):
  node word (64 bit): bit63 done | bits62:58 feature index (0..25) | bits57:0 threshold   (internal node)
                      bit63 done=1 | bits62:60 class (1..5, Wake=1)                      (leaf)
  address:  level-m node k has global address a = 2^m - 1 + k; children 2a+1 (x <= t) and 2a+2 (x > t).
  features: 58-bit UNSIGNED fixed point, 28 fractional bits. Some features (e.g. sub-band means) are negative, so both
            features and thresholds are offset by +2^29 before encoding (order-preserving; the RTL comparator is
            unsigned). Leaves shallower than depth 9 are replicated down to level 9 (tree completion).

Outputs: rtl_sim/  (hex ROMs named *.mif for the behavioural Memory model, test vectors, expected labels)
         quartus_mif/ (real Quartus .mif files for the original project)
Then runs Icarus Verilog in a Debian container and compares RTL output with the software model.
"""
import os, pickle, subprocess, json, shutil
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
RTL = os.environ.get('P12_RTL', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rtl'))
CSV = os.environ.get('P12_CSV', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'sleep_staging.csv'))
SIM, QMIF = os.path.join(HERE, 'rtl_sim'), os.path.join(HERE, 'quartus_mif')
LEVELS, FRAC, OFFSET, NSLOT, N_TEST = 10, 28, 2 ** 29, 26, 2000
MASK58 = (1 << 58) - 1


def fx(v):
    """Real -> 58-bit unsigned fixed point with offset (floor, so encoded(x) <= encoded(t) whenever x <= t)."""
    q = np.floor((np.asarray(v, np.float64) + OFFSET) * (1 << FRAC)).astype(object)
    assert all(0 <= int(x) <= MASK58 for x in np.atleast_1d(q))
    return q


def tree_levels(est):
    t = est.tree_
    words = [[0] * (1 << m) for m in range(LEVELS)]

    def fill(node, m, k, leaf_class=None):
        if m == LEVELS:
            return
        if leaf_class is None and t.children_left[node] == -1:
            leaf_class = int(np.argmax(t.value[node, 0])) + 1          # classes 1..5
        if leaf_class is not None:
            words[m][k] = (1 << 63) | (leaf_class << 60)
            fill(node, m + 1, 2 * k, leaf_class); fill(node, m + 1, 2 * k + 1, leaf_class)
        else:
            assert m < LEVELS - 1, 'tree deeper than 9'
            words[m][k] = (int(t.feature[node]) << 58) | int(fx(t.threshold[node]))
            fill(t.children_left[node], m + 1, 2 * k); fill(t.children_right[node], m + 1, 2 * k + 1)

    fill(0, 0, 0)
    return words


def hw_reference(forest_words, Xe):
    """Bit-accurate software model of the RTL: traversal on encoded integers + MajorityVote.v tie rule."""
    out = []
    for x in Xe:
        counts = [0] * 6
        for words in forest_words:
            a = 0
            for m in range(LEVELS):
                w = words[m][a - (1 << m) + 1]
                f = (w >> 58) & 31
                sel = x[f] if f < NSLOT else MASK58
                a = 2 * a + (1 if sel > (w & MASK58) else 0) + 1
            counts[(w >> 60) & 7] += 1
        best, lab = counts[1], 1
        for c in range(2, 6):
            if best < counts[c]:
                best, lab = counts[c], c
        out.append(lab)
    return np.array(out)


def main():
    import sys
    src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'results')
    tag = sys.argv[2] if len(sys.argv) > 2 else 'rf_hw'
    d = pickle.load(open(os.path.join(src, f'5class_{tag}_fold0_model.pkl'), 'rb'))
    rf, feats, te = d['model'], d['feats'], d['test_idx']
    assert len(rf.estimators_) == 10 and len(feats) <= NSLOT
    forest = [tree_levels(e) for e in rf.estimators_]

    for p in (SIM, QMIF):
        shutil.rmtree(p, ignore_errors=True); os.makedirs(p)
    for i, words in enumerate(forest, 1):
        for m, lvl in enumerate(words):
            name = f'Tree{i}_Level{m}_mem.mif'
            open(os.path.join(SIM, name), 'w').write('\n'.join(f'{w:016X}' for w in lvl) + '\n')
            body = '\n'.join(f'\t{k}\t:\t{w:016X};' for k, w in enumerate(lvl))
            open(os.path.join(QMIF, name), 'w').write(
                f'WIDTH=64;\nDEPTH={len(lvl)};\n\nADDRESS_RADIX=UNS;\nDATA_RADIX=HEX;\n\nCONTENT BEGIN\n{body}\nEND;\n')

    # held-out test epochs from the fold-0 test participants (never seen in training)
    rng = np.random.default_rng(0)
    pick = np.sort(rng.choice(te, N_TEST, replace=False))
    df = pd.read_csv(CSV, usecols=feats + ['Stage_Label'], engine='pyarrow')
    X = df[feats].to_numpy(np.float32)[pick]
    y = df.Stage_Label.to_numpy().astype(int)[pick]
    Xe = [[int(v) for v in fx(row)] + [0] * (NSLOT - len(feats)) for row in X]
    vec = [''.join(f'{v:058b}' for v in row) for row in Xe]
    open(os.path.join(SIM, 'vectors.bin'), 'w').write('\n'.join(vec) + '\n')

    sk_soft = rf.predict(X) + 1                                   # sklearn (probability averaging)
    per_tree = np.stack([e.predict(X).astype(int) for e in rf.estimators_])   # hard votes (class indices)
    ref = hw_reference(forest, Xe)

    tb = f'''`timescale 1ns/1ps
module tb;
  reg clk = 0, reset = 0; reg [1507:0] Data = 0; wire [2:0] class_label;
  reg [1507:0] vecs [0:{N_TEST - 1}]; integer i, fo;
  RandomForest dut(.Data(Data), .clk(clk), .reset(reset), .class_label(class_label));
  always #4.35 clk = ~clk;   // functional simulation; results are counted in cycles
  initial begin
    $readmemb("vectors.bin", vecs); fo = $fopen("rtl_out.txt", "w");
    #20 reset = 1;
    for (i = 0; i < {N_TEST + 20}; i = i + 1) begin
      @(negedge clk); Data = (i < {N_TEST}) ? vecs[i] : 1508'b0;
      @(posedge clk); #1 $fdisplay(fo, "%0d", class_label);
    end
    $fclose(fo); $finish;
  end
endmodule
'''
    open(os.path.join(SIM, 'tb.v'), 'w').write(tb)
    # behavioural stand-in for the Intel altsyncram ROM (same ports/params as Memory.v, synchronous read)
    open(os.path.join(SIM, 'Memory_sim.v'), 'w').write('''module Memory #(parameter Num_Words = 512, parameter Init_File = "x.mif")
  (input [8:0] address, input clock, input [63:0] data, input wren, output reg [63:0] q);
  reg [63:0] mem [0:Num_Words-1];
  initial $readmemh(Init_File, mem);
  always @(posedge clock) q <= mem[address];
endmodule
''')
    for f in ('RandomForest.v', 'Tree.v', 'TreeLevel.v', 'ClassCounter.v', 'MajorityVote.v'):
        shutil.copy(os.path.join(RTL, f), SIM)
    cmd = ('apt-get -qq update >/dev/null && apt-get -qq install -y iverilog >/dev/null && cd /w && '
           'iverilog -g2005 -o sim tb.v RandomForest.v Tree.v TreeLevel.v ClassCounter.v MajorityVote.v Memory_sim.v && vvp -n sim')
    r = subprocess.run(['docker', 'run', '--rm', '-v', f'{SIM}:/w', 'debian:stable-slim', 'sh', '-c', cmd],
                       capture_output=True, text=True)
    print(r.stdout[-2000:], r.stderr[-2000:])
    raw = np.array([int(l) if l.strip().isdigit() else 0 for l in open(os.path.join(SIM, 'rtl_out.txt'))])
    # find the pipeline latency (cycles) that aligns RTL output with the bit-accurate reference
    best = max(range(8, 18), key=lambda L: np.mean(raw[L:L + N_TEST] == ref))
    rtl = raw[best:best + N_TEST]
    res = {'n_test_epochs': N_TEST, 'test_participants_fold': 0, 'pipeline_latency_cycles': best,
           'rtl_vs_bitaccurate_model': float(np.mean(rtl == ref)),
           'rtl_vs_sklearn_soft_vote': float(np.mean(rtl == sk_soft)),
           'rtl_vs_float_hard_vote': float(np.mean(rtl == hw_reference_float(per_tree))),
           'rtl_accuracy_vs_labels': float(np.mean(rtl == y + 1)),
           'sklearn_accuracy_vs_labels': float(np.mean(sk_soft == y + 1)),
           'rtl_class_hist': np.bincount(rtl, minlength=6)[1:].tolist(),
           'features': feats, 'fixed_point': '58-bit unsigned, 28 fractional bits, +2^29 offset'}
    json.dump(res, open(os.path.join(HERE, 'results', f'rtl_verification_{tag}.json'), 'w'), indent=1)
    print(json.dumps(res, indent=1))


def hw_reference_float(per_tree):
    """Hard majority vote on float predictions with the RTL tie rule (lowest class index wins)."""
    out = []
    for votes in per_tree.T:
        c = np.bincount(votes, minlength=5)
        out.append(int(np.argmax(c)) + 1)   # argmax returns first max = lowest index, same as MajorityVote.v
    return np.array(out)


if __name__ == '__main__':
    main()
