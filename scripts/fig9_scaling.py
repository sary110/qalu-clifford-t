import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

# ---- Font settings: 8 pt, close to the caption size in the TQE template ----
plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Times", "STIXGeneral", "DejaVu Serif"],
    "mathtext.fontset": "stix",
    "font.size": 8,
    "axes.labelsize": 8,
    "xtick.labelsize": 8,
    "ytick.labelsize": 8,
    "legend.fontsize": 7.5,
    "pdf.fonttype": 42,   # embed TrueType fonts -> text stays vector/searchable
    "ps.fonttype": 42,
})

# Reference number of [A38] in the compiled manuscript (update if the bibliography order changes)
REF_A38 = 24

n = np.array([2, 4, 8, 16, 32])

# ---- Proposed QALU ----
Tcount = 22 * n - 7
Tdepth = 9 * n - 3
Nq = 4 * n + 3          # total qubits (n >= 2)
garbage = n - 1
ancilla = 2 * n - 1
QCncv = 19 * n - 5
N2q = 37 * n - 10       # two-qubit (CNOT) gates
N1q = 34 * n - 9        # single-qubit gates

# ---- Reference fault-tolerant design [A38] (Table tab:nbit_formulas) ----
Tcount_r = 29 * n - 7
Tdepth_r = 9 * n
garbage_r = 4 * n - 1

C = {'tc': '#1f77b4', 'td': '#d62728', 'q': '#2ca02c', 'g': '#7f7f7f',
     'n2': '#9467bd', 'n1': '#ff7f0e', 'qc': '#8c564b', 'an': '#e377c2'}

# One-column width in the TQE template = 85.29 mm = 3.36 in
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(3.36, 4.6))

def style(ax, ymax, step):
    ax.set_xticks(n)
    ax.set_xlim(0, 34)
    ax.set_ylim(0, ymax)
    ax.set_yticks(np.arange(0, ymax + 1, step))
    ax.set_xlabel(r'Operand width $n$ (bits)')
    ax.set_ylabel('Count')
    ax.grid(True, linewidth=0.3, alpha=0.6)
    for s in ['top', 'right']:
        ax.spines[s].set_visible(False)

# ---------------- (a) Proposed vs. [A38] ----------------
pairs = [(Tcount, Tcount_r, C['tc'], 'o', r'$T$-count'),
         (Tdepth, Tdepth_r, C['td'], '^', r'$T$-depth'),
         (garbage, garbage_r, C['g'], 'D', 'Garbage')]
for prop, ref, col, mk, _ in pairs:
    ax1.plot(n, prop, color=col, marker=mk, ms=3.2, lw=1.1, ls='-')
    ax1.plot(n, ref, color=col, marker=mk, ms=3.2, lw=1.1, ls='--',
             mfc='white', mew=0.9)
style(ax1, 1000, 200)
metric_h = [Line2D([], [], color=col, marker=mk, ms=3.2, lw=1.1, label=lab)
            for _, _, col, mk, lab in pairs]
style_h = [Line2D([], [], color='black', lw=1.1, ls='-', label='Proposed'),
           Line2D([], [], color='black', lw=1.1, ls='--', label='[%d]' % REF_A38)]
leg1 = ax1.legend(handles=metric_h, loc='upper left', frameon=False,
                  handlelength=2.0, labelspacing=0.3)
ax1.add_artist(leg1)
ax1.legend(handles=style_h, loc='upper left', bbox_to_anchor=(0.36, 1.0),
           frameon=False, handlelength=2.2, labelspacing=0.3)
ax1.text(0.5, -0.33, '(a)', transform=ax1.transAxes, ha='center', va='top')

# ---------------- (b) Proposed QALU resources ----------------
ax2.plot(n, N2q,   color=C['n2'], marker='P', ms=3.5, lw=1.1, ls='-',
         label=r'Two-qubit gates $= 37n-10$')
ax2.plot(n, N1q,   color=C['n1'], marker='X', ms=3.5, lw=1.1, ls='--',
         label=r'Single-qubit gates $= 34n-9$')
ax2.plot(n, QCncv, color=C['qc'], marker='s', ms=3.2, lw=1.1, ls='-.',
         label=r'$QC_{\mathrm{NCV}} = 19n-5$')
ax2.plot(n, Nq,    color=C['q'], marker='*', ms=4.0, lw=1.1, ls='--',
         label=r'Qubits $= 4n+3$')
ax2.plot(n, ancilla, color=C['an'], marker='D', ms=3.0, lw=1.1, ls=':',
         label=r'Ancilla $= 2n-1$')
style(ax2, 1200, 200)
ax2.legend(loc='upper left', frameon=False, handlelength=2.2, labelspacing=0.3)
ax2.text(0.5, -0.33, '(b)', transform=ax2.transAxes, ha='center', va='top')

plt.tight_layout(pad=0.2, h_pad=1.2)
plt.savefig('Fig9.pdf', bbox_inches='tight', pad_inches=0.02)   # vector, use this in LaTeX
plt.savefig('Fig9_preview.png', dpi=300, bbox_inches='tight', pad_inches=0.02)
