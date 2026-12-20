import matplotlib.pyplot as plt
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
    "legend.fontsize": 8,
    "pdf.fonttype": 42,   # embed TrueType fonts -> text stays searchable/vector
    "ps.fonttype": 42,
})

# Data (unchanged)
# Reference numbers as they appear in the compiled manuscript (update if the bibliography order changes)
REF = {'A13': 21, 'A31': 22, 'A37': 23, 'A38': 24}
labels = ['[%d]' % REF['A31'], 'Design 1 [%d]' % REF['A13'], 'Design 2 [%d]' % REF['A13'], 'Design 3 [%d]' % REF['A13'], '[%d]' % REF['A37'], '[%d]' % REF['A38'],
          'Garbage-free [%d]' % REF['A38'], 'Proposed design']
garbage_outputs = [5, 3, 4, 1, 1, 3, 0, 0]
t_count = [44, 40, 35, 22, 15, 22, 42, 15]
t_depth = [15, 14, 11, 9, 6, 9, 18, 6]

x = np.arange(len(labels))
width = 0.27

# One-column width in the TQE template = 85.29 mm = 3.36 in
fig, ax = plt.subplots(figsize=(3.36, 2.6))
ax.bar(x - width, garbage_outputs, width, label='Garbage outputs',
       color='#4C72B0', edgecolor='black', linewidth=0.4)
ax.bar(x, t_count, width, label='T-count',
       color='#DD8452', edgecolor='black', linewidth=0.4, hatch='////')
ax.bar(x + width, t_depth, width, label='T-depth',
       color='#55A868', edgecolor='black', linewidth=0.4, hatch='....')

# Mark zero-valued garbage bars so they are not mistaken for missing data
for i, v in enumerate(garbage_outputs):
    if v == 0:
        ax.text(x[i] - width, 0.6, '0', ha='center', va='bottom', fontsize=7)

# No title: the figure caption in the paper replaces it
ax.set_ylabel('Count')
ax.set_xticks(x)
ax.set_xticklabels(labels, rotation=35, ha='right', rotation_mode='anchor')
ax.tick_params(axis='x', length=0, pad=2)
ax.set_ylim(0, 52)
ax.set_axisbelow(True)
ax.yaxis.grid(True, linewidth=0.3, alpha=0.6)
for s in ['top', 'right']:
    ax.spines[s].set_visible(False)
ax.legend(ncol=3, loc='upper center', bbox_to_anchor=(0.5, 1.13),
          frameon=False, handlelength=1.4, columnspacing=1.0, handletextpad=0.4)

plt.tight_layout(pad=0.2)
plt.savefig('Fig8.pdf', bbox_inches='tight', pad_inches=0.02)   # vector, use this in LaTeX
plt.savefig('Fig8_preview.png', dpi=300, bbox_inches='tight', pad_inches=0.02)

