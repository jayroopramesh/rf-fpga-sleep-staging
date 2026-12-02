"""Vector redraws of the manuscript diagrams (Figs. 1, 6, 7, 8), corrected to match the revised method and RTL."""
import os, pickle
os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from labels import disp

plt.rcParams.update({'font.family': 'serif', 'font.serif': ['Times New Roman', 'Times', 'DejaVu Serif'],
                     'pdf.fonttype': 42, 'ps.fonttype': 42, 'font.size': 8, 'mathtext.fontset': 'stix'})
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, 'results', 'figures')
INK, FILL, DARK, ACC = '#1a1a1a', '#eef2f7', '#1f4e79', '#dbe8f5'


def box(ax, x, y, w, h, text='', fc=FILL, ec=INK, lw=0.8, fs=8, bold=False, color=INK, r=0.012, ls='-', ha='center'):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f'round,pad=0,rounding_size={r}', fc=fc, ec=ec, lw=lw, ls=ls))
    if text:
        tx = x + w / 2 if ha == 'center' else x + 0.01
        ax.text(tx, y + h / 2, text, ha=ha, va='center', fontsize=fs, color=color, fontweight='bold' if bold else 'normal', linespacing=1.15)


def arrow(ax, x0, y0, x1, y1, lw=1.0, style='-|>', ls='-', color=INK, ms=7):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle=style, mutation_scale=ms, lw=lw, color=color, ls=ls, shrinkA=0, shrinkB=0))


def vdots(ax, x, y, gap=0.018):
    for k in (-1, 0, 1): ax.plot([x], [y + k * gap], 'o', ms=1.8, color=INK)


def canvas(w, h):
    fig = plt.figure(figsize=(w, h)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis('off'); return fig, ax


def save(fig, name):
    fig.savefig(os.path.join(OUT, name + '.pdf')); fig.savefig(os.path.join(OUT, name + '.png'), dpi=300); plt.close(fig)


# ---------------------------------------------------------------- Fig. 1: pipeline with host / FPGA partition
def fig_pipeline():
    fig, ax = canvas(7.0, 3.3)
    box(ax, 0.01, 0.02, 0.75, 0.96, fc='white', ec='#888888', ls='--', r=0.015)
    ax.text(0.03, 0.10, 'Host\n(software, offline:\nPython)', fontsize=8.5, fontweight='bold', color='#555555', va='center')
    box(ax, 0.78, 0.04, 0.21, 0.94, fc='white', ec=DARK, lw=1.2, r=0.015)
    ax.text(0.885, 0.925, 'FPGA\n(Cyclone IV E)', fontsize=8.5, fontweight='bold', color=DARK, ha='center', va='center')
    # (1) preprocessing
    ax.text(0.03, 0.885, '1  Preprocessing', fontsize=8.5, fontweight='bold')
    box(ax, 0.03, 0.70, 0.20, 0.15, 'C3 EEG (WSC PSG)\n1,121 participants,\n2,531 recordings')
    box(ax, 0.03, 0.47, 0.20, 0.17, 'Zero-phase FIR\nhigh-pass filter, 1 Hz')
    box(ax, 0.03, 0.33, 0.20, 0.10, '30-s epochs, scored\nW / N1 / N2 / N3+N4 / REM', fs=7.2)
    arrow(ax, 0.13, 0.70, 0.13, 0.64); arrow(ax, 0.13, 0.47, 0.13, 0.43)
    # (2) features
    ax.text(0.27, 0.885, '2  Feature extraction', fontsize=8.5, fontweight='bold')
    box(ax, 0.27, 0.62, 0.21, 0.23, 'db4 DWT (6 levels)\nCA6, CD6, CD5, CD4\n→ sub-band statistics\n(crossings, percentiles,\nmean, SD, RMS, …)', fs=7.4)
    box(ax, 0.27, 0.37, 0.21, 0.21, 'Non-linear measures\nWelch entropy, ApEn,\nSampEn, PermEn, Petrosian,\nHjorth, DFA, Katz,\nHiguchi, LZC', fs=7.4)
    arrow(ax, 0.23, 0.38, 0.27, 0.47); arrow(ax, 0.23, 0.38, 0.27, 0.70)
    # (3) CV
    ax.text(0.52, 0.885, '3  Subject-level 5-fold CV', fontsize=8.5, fontweight='bold')
    box(ax, 0.52, 0.78, 0.21, 0.08, 'Folds grouped by participant', fs=7.4, fc=ACC)
    box(ax, 0.52, 0.64, 0.21, 0.11, 'Feature ranking on training\nfolds only (ET + MI, |r| ≤ 0.95)\n→ top 24 of 55', fs=7.2)
    box(ax, 0.52, 0.535, 0.21, 0.075, 'Tuning on inner grouped split', fs=7.4)
    box(ax, 0.52, 0.415, 0.21, 0.10, 'Random forest\nfull: 75 trees\nhardware: 10 trees, depth 9', fs=7.0, fc=DARK, color='white')
    box(ax, 0.52, 0.33, 0.21, 0.065, 'Evaluation on held-out participants', fs=7.2)
    for y0, y1 in ((0.78, 0.75), (0.64, 0.61), (0.535, 0.51), (0.42, 0.395)):
        arrow(ax, 0.625, y0, 0.625, y1)
    arrow(ax, 0.48, 0.49, 0.52, 0.69)
    # export + FPGA
    box(ax, 0.30, 0.05, 0.43, 0.18, 'Fixed-point export\ntrees completed to 10 levels → 64-bit node ROMs (.mif)\nfeatures → 58-bit fixed point (offset $2^{29}$) → board SRAM', fs=7.2, fc=ACC)
    arrow(ax, 0.625, 0.33, 0.625, 0.23)
    box(ax, 0.80, 0.60, 0.17, 0.22, 'SRAM → feature\nconcatenator\n(1,508-bit vector)', fs=7.4)
    box(ax, 0.80, 0.33, 0.17, 0.24, '10 pipelined trees\n→ vote counters\n→ majority voter\n(11-cycle latency,\n14.02 MHz)', fs=7.4, fc=DARK, color='white')
    box(ax, 0.80, 0.08, 0.17, 0.15, 'Sleep stage\nW / N1 / N2 /\nN3+N4 / REM', fs=7.6, fc=ACC)
    arrow(ax, 0.73, 0.14, 0.80, 0.68); arrow(ax, 0.885, 0.60, 0.885, 0.57); arrow(ax, 0.885, 0.33, 0.885, 0.23)
    save(fig, 'fig_pipeline')


# ---------------------------------------------------------------- Fig. 6: hardware RF design overview
def fig_hw():
    fig, ax = canvas(6.2, 4.2)
    box(ax, 0.12, 0.90, 0.76, 0.05, 'Input register', fc=FILL)
    ax.text(0.04, 0.925, 'CLK', fontsize=8, style='italic', va='center'); arrow(ax, 0.075, 0.925, 0.12, 0.925)
    ax.text(0.96, 0.925, 'RESET', fontsize=8, style='italic', va='center', ha='right'); arrow(ax, 0.905, 0.925, 0.88, 0.925)
    ax.text(0.5, 0.875, 'Data [1507:0]  (26 × 58-bit feature slots)', fontsize=7.5, ha='center', style='italic')
    xs = [0.12, 0.37, 0.70]
    for k, x0 in enumerate(xs):
        name = ['Tree 1', 'Tree 2', 'Tree 10'][k]
        box(ax, x0, 0.47, 0.18, 0.37, fc='white', r=0.02)
        ax.text(x0 + 0.01, 0.815, name, fontsize=8, style='italic')
        for j, (lab, y) in enumerate((('Level 0', 0.735), ('Level 1', 0.645), ('Level 9', 0.51))):
            box(ax, x0 + 0.03, y, 0.12, 0.055, lab, fc=FILL, fs=7.5)
        for y0, y1 in ((0.735, 0.70), (0.645, 0.565)):
            arrow(ax, x0 + 0.06, y0, x0 + 0.06, y1, lw=0.7); arrow(ax, x0 + 0.12, y0, x0 + 0.12, y1, lw=0.7)
        ax.text(x0 + 0.055, 0.718, 'Data', fontsize=6.5, style='italic', ha='right'); ax.text(x0 + 0.125, 0.718, 'Addr.', fontsize=6.5, style='italic')
        vdots(ax, x0 + 0.09, 0.605)
        arrow(ax, x0 + 0.09, 0.90, x0 + 0.09, 0.79, lw=0.8)
        arrow(ax, x0 + 0.09, 0.51, x0 + 0.09, 0.40, lw=0.8)
        ax.text(x0 + 0.095, 0.44, 'Class [2:0]', fontsize=7, style='italic')
    ax.text(0.615, 0.66, '• • •', fontsize=14, ha='center', va='center')
    box(ax, 0.20, 0.27, 0.60, 0.12, '', fc=FILL)
    ax.text(0.5, 0.355, 'Class counters (one per stage)', fontsize=8, ha='center')
    for k, lab in enumerate(['W', 'N1', 'N2', 'N3+N4', 'REM']):
        box(ax, 0.23 + k * 0.112, 0.285, 0.095, 0.045, lab, fc='white', fs=7)
    box(ax, 0.32, 0.13, 0.36, 0.09, 'Majority voter (ties → lower class index)', fc=FILL, fs=7.8)
    arrow(ax, 0.5, 0.27, 0.5, 0.22)
    box(ax, 0.12, 0.03, 0.76, 0.05, 'Output register', fc=FILL)
    arrow(ax, 0.5, 0.13, 0.5, 0.08); ax.text(0.51, 0.10, 'Class [2:0]', fontsize=7, style='italic')
    ax.text(0.04, 0.055, 'CLK', fontsize=8, style='italic', va='center'); arrow(ax, 0.075, 0.055, 0.12, 0.055)
    ax.text(0.96, 0.055, 'RESET', fontsize=8, style='italic', va='center', ha='right'); arrow(ax, 0.905, 0.055, 0.88, 0.055)
    save(fig, 'fig_hwdesign')


# ---------------------------------------------------------------- Fig. 7: internal structure of one hardware tree (re-run model)
def fig_tree():
    d = pickle.load(open(os.path.join(H, 'results', '5class_rf_hw_fold0_model.pkl'), 'rb'))
    est, feats = d['model'].estimators_[0], d['feats']
    t = est.tree_; L, Rr = t.children_left, t.children_right
    NAMES = ['Wake', 'N1', 'N2', 'N3+N4', 'REM']
    COL = ['#f4b183', '#a9d18e', '#9dc3e6', '#2f5597', '#f4a6d7']
    cls = lambda n: int(np.argmax(t.value[n, 0]))
    def label(n):
        c = cls(n)
        if L[n] == -1:
            return f'node #{n}\nsamples = {t.n_node_samples[n]:,}\nclass = {NAMES[c]}'
        return f'node #{n}\n{disp(feats[t.feature[n]])} ≤ {t.threshold[n]:.4g}\nsamples = {t.n_node_samples[n]:,}\nclass = {NAMES[c]}'
    fig, ax = canvas(7.16, 3.7)
    levels = [[0], [L[0], Rr[0]], [L[L[0]], Rr[L[0]], L[Rr[0]], Rr[Rr[0]]]]
    ys = [0.86, 0.66, 0.46]; w, h = 0.17, 0.12
    pos = {}
    for li, nodes in enumerate(levels):
        for k, n in enumerate(nodes):
            x = (k + 0.5) / len(nodes)
            pos[n] = (x, ys[li])
            c = cls(n)
            box(ax, x - w / 2, ys[li] - h / 2, w, h, label(n), fc=COL[c], fs=6.4, color='white' if c == 3 else INK, r=0.01)
        ax.plot([0, 1], [ys[li] - h / 2 - 0.02] * 2, ls='--', lw=0.5, color='#999999')
        ax.text(0.003, ys[li] - h / 2 - 0.012, f'Level {li}', fontsize=7, ha='left', color='#555555')
    for li in range(2):
        for n in levels[li]:
            for ch, lab in ((L[n], 'True'), (Rr[n], 'False')):
                if ch in pos:
                    arrow(ax, pos[n][0], pos[n][1] - h / 2, pos[ch][0], pos[ch][1] + h / 2, lw=1.0)
    ax.text(0.36, 0.80, 'True (≤)', fontsize=7, ha='right'); ax.text(0.64, 0.80, 'False (>)', fontsize=7)
    for n in levels[2]:
        vdots(ax, pos[n][0], 0.31, gap=0.025)
    # one real leaf per class
    leaves = [n for n in range(t.node_count) if L[n] == -1]
    pick = []
    for c in range(5):
        cand = [n for n in leaves if cls(n) == c]
        if cand: pick.append(max(cand, key=lambda n: t.n_node_samples[n]))
    box(ax, 0.03, 0.03, 0.94, 0.21, fc='white', r=0.015)
    for k, n in enumerate(pick):
        x = (k + 0.5) / len(pick) * 0.94 + 0.03; c = cls(n)
        box(ax, x - 0.075, 0.06, 0.15, 0.12, label(n), fc=COL[c], fs=6.4, color='white' if c == 3 else INK, r=0.01)
    ax.text(0.5, 0.205, 'Example leaves (largest leaf of each class); trees are completed to Level 9, and the forest output is the majority vote of 10 trees', fontsize=7, ha='center')
    save(fig, 'fig_tree')
    return pick


# ---------------------------------------------------------------- Fig. 8: deployment stages (match the text)
def fig_stages():
    fig, ax = canvas(3.45, 2.1)
    S = ['Train RF\n(10 trees,\ndepth 9)', 'Complete\ntrees (1,023\nnodes)', 'Encode\nnodes (64-bit,\n.mif)', 'Features to\n58-bit fixed\npoint',
         'RTL design\n(Verilog)', 'RTL\nsimulation vs.\nsoftware model', 'Synthesis,\nP&R, timing\n(Quartus)', 'On-board\ndemo (DE2-115,\n2022)']
    w, h = 0.215, 0.30
    for k, s in enumerate(S):
        row, col = divmod(k, 4)
        x = 0.02 + col * 0.245; y = 0.56 if row == 0 else 0.08
        box(ax, x, y, w, h, s, fc=DARK if k in (5, 6) else FILL, color='white' if k in (5, 6) else INK, fs=7, r=0.02)
        ax.text(x + 0.02, y + h - 0.04, str(k + 1), color='white', fontsize=6.5, ha='center', va='center', fontweight='bold',
                bbox=dict(boxstyle='circle,pad=0.18', fc=INK, ec=INK))
        if col < 3:
            arrow(ax, x + w, y + h / 2, x + 0.245, y + h / 2, lw=0.9, ms=6)
    arrow(ax, 0.02 + 3 * 0.245 + w / 2, 0.56, 0.02 + w / 2, 0.38, lw=0.9, ms=6, style='-|>')
    save(fig, 'fig_stages')


if __name__ == '__main__':
    fig_pipeline(); fig_hw(); p = fig_tree(); fig_stages(); print('leaves shown', p)
