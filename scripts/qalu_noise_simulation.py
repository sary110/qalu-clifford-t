"""
Noise analysis of the proposed 1-bit QALU (Clifford+T) with Qiskit Aer.

Outputs (all from ONE run, so the table and the figure always agree):
  - Average state fidelity per noise model (printed + saved to fidelity_summary.csv)
  - Per-input fidelities (saved to fidelity_per_input.csv)
  - Fig12.pdf : fidelity for each of the 32 input configurations (TQE one-column format)

The density-matrix simulation is deterministic: running this script again with the
same parameters gives exactly the same numbers.
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import qiskit
import qiskit_aer
from qiskit import QuantumCircuit, QuantumRegister, transpile
from qiskit_aer import AerSimulator
from qiskit.quantum_info import state_fidelity
from qiskit_aer.noise import (
    NoiseModel, depolarizing_error,
    amplitude_damping_error, phase_damping_error,
    thermal_relaxation_error
)

try:
    from IPython.display import display
except ImportError:          # running as a plain .py script
    display = print

DRAW_CIRCUIT = False         # set True to draw the circuit (needs: pip install pylatexenc)
SEED = 1234                  # fixed seed (the density-matrix method is exact anyway)

# ---------------------------------------------------------
# 1. Registers
# ---------------------------------------------------------
qr_A       = QuantumRegister(1, "A")
qr_B       = QuantumRegister(1, "B")
qr_Cin     = QuantumRegister(1, "Cin")
qr_S1      = QuantumRegister(1, "S1")
qr_Ancilla = QuantumRegister(1, "Ancilla")
qr_S2      = QuantumRegister(1, "S2")

regs = [qr_A, qr_B, qr_Cin, qr_S1, qr_Ancilla, qr_S2]

# ---------------------------------------------------------
# 2. Circuit data (Clifford+T, loaded from the Quirk JSON file)
# ---------------------------------------------------------
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(HERE, "..", "results")
os.makedirs(RESULTS, exist_ok=True)
with open(os.path.join(HERE, "..", "circuit", "qalu_1bit_clifford_t.json"), encoding="utf-8") as f:
    quirk_data = json.load(f)        # same circuit as the Quirk link in ../circuit/quirk_link.txt

# ---------------------------------------------------------
# 3. Circuit construction
# ---------------------------------------------------------
def build_circuit(initial_bits):
    qc = QuantumCircuit(*regs)

    # Input initialization
    for i, b in enumerate(initial_bits):
        if b == 1:
            qc.x(regs[i][0])

    for col in quirk_data["cols"]:
        controls, targets = [], []
        for q, gate in enumerate(col):
            if gate == "X":
                targets.append(q)
            elif gate == "H":
                qc.h(regs[q][0])
            elif gate == "Z^¼":
                qc.t(regs[q][0])
            elif gate == "Z^-¼":
                qc.tdg(regs[q][0])
            elif gate == "Z^½":
                qc.s(regs[q][0])
            elif gate == "Z^-½":
                qc.sdg(regs[q][0])
            elif gate == "•":
                controls.append(regs[q][0])

        for t in targets:
            if len(controls) == 0:
                qc.x(regs[t][0])
            elif len(controls) == 1:
                qc.cx(controls[0], regs[t][0])
            elif len(controls) == 2:
                qc.ccx(controls[0], controls[1], regs[t][0])
            else:
                qc.mcx(controls, regs[t][0])
    return qc


if DRAW_CIRCUIT:
    display(build_circuit([1, 0, 1, 0, 0, 1]).draw("mpl"))

# ---------------------------------------------------------
# 4. Input configurations: 5 functional inputs + 1 ancilla fixed at |0>
# ---------------------------------------------------------
NUM_FUNCTIONAL_INPUTS = 5
NUM_INPUTS = 2 ** NUM_FUNCTIONAL_INPUTS      # 32
FIXED_ZERO_INDEX = 4                         # position of the ancilla in `regs`


def make_initial_bits(i):
    """Six-bit input: five variable bits (A, B, Cin, S1, S2) and the ancilla fixed at 0."""
    if not 0 <= i < NUM_INPUTS:
        raise ValueError(f"Input index must be between 0 and {NUM_INPUTS - 1}.")
    bits = [int(bit) for bit in f"{i:05b}"]
    bits.insert(FIXED_ZERO_INDEX, 0)
    return bits

# ---------------------------------------------------------
# 5. Noise parameters (must match the values reported in the paper)
# ---------------------------------------------------------
T1_ns   = 110e3      # 110 us
T2_ns   = 85e3       # 85 us
t_1q_ns = 35
t_2q_ns = 280
p1 = 0.0015
p2 = 0.012

ONE_QUBIT_GATES = ['h', 't', 'tdg', 's', 'sdg', 'x']
TWO_QUBIT_GATES = ['cx']


def make_model(err_1q, err_2q):
    m = NoiseModel()
    m.add_all_qubit_quantum_error(err_1q, ONE_QUBIT_GATES)
    m.add_all_qubit_quantum_error(err_2q, TWO_QUBIT_GATES)
    return m


def get_noise_models():
    gamma1 = 1 - np.exp(-t_1q_ns / T1_ns)
    gamma2 = 1 - np.exp(-t_2q_ns / T1_ns)
    lam1   = 1 - np.exp(-t_1q_ns / T2_ns)
    lam2   = 1 - np.exp(-t_2q_ns / T2_ns)

    ad2 = amplitude_damping_error(gamma2)
    pd2 = phase_damping_error(lam2)
    tr2 = thermal_relaxation_error(T1_ns, T2_ns, t_2q_ns)

    return {
        "Depolarizing":      make_model(depolarizing_error(p1, 1), depolarizing_error(p2, 2)),
        "AmplitudeDamping":  make_model(amplitude_damping_error(gamma1), ad2.tensor(ad2)),
        "PhaseDamping":      make_model(phase_damping_error(lam1), pd2.tensor(pd2)),
        "ThermalRelaxation": make_model(thermal_relaxation_error(T1_ns, T2_ns, t_1q_ns),
                                        tr2.tensor(tr2)),
    }

# ---------------------------------------------------------
# 6. Simulation
# ---------------------------------------------------------
print("=" * 60)
print(f"  QALU NOISE ANALYSIS ON {NUM_INPUTS} INPUT CONFIGURATIONS")
print(f"  qiskit {qiskit.__version__}, qiskit-aer {qiskit_aer.__version__}")
print("=" * 60)

# Ideal reference states (computed once)
sim_ideal = AerSimulator(method='statevector', seed_simulator=SEED)
ideal_states = []
for i in range(NUM_INPUTS):
    qc = build_circuit(make_initial_bits(i))
    qc.save_statevector()
    compiled = transpile(qc, sim_ideal, optimization_level=0)
    ideal_states.append(sim_ideal.run(compiled).result().data(0)['statevector'])

# Noisy simulations (fresh result containers on every run)
noise_models = get_noise_models()
noise_fidelity_dict = {name: [] for name in noise_models}

for name, noise_model in noise_models.items():
    print(f"Analyzing {name} noise model...")
    sim_noisy = AerSimulator(method='density_matrix', noise_model=noise_model,
                             seed_simulator=SEED)
    for i in range(NUM_INPUTS):
        qc = build_circuit(make_initial_bits(i))
        qc.save_density_matrix()
        compiled = transpile(qc, sim_noisy, optimization_level=0)
        noisy_dm = sim_noisy.run(compiled).result().data(0)['density_matrix']
        noise_fidelity_dict[name].append(float(state_fidelity(ideal_states[i], noisy_dm)))

# ---------------------------------------------------------
# 7. Results table (use these numbers in the paper)
# ---------------------------------------------------------
df_summary = pd.DataFrame([
    {"Noise Model": name,
     "Average State Fidelity": round(np.mean(f), 4),
     "Min": round(np.min(f), 4),
     "Max": round(np.max(f), 4)}
    for name, f in noise_fidelity_dict.items()
])

print("\n" + "=" * 60)
print("   FINAL REPORT (QUANTUM STATE FIDELITY)")
print("=" * 60)
display(df_summary)

df_summary.to_csv(os.path.join(RESULTS, "fidelity_summary.csv"), index=False)
pd.DataFrame({"input_index": np.arange(1, NUM_INPUTS + 1),
              "input_bits_A_B_Cin_S1_anc_S2": ["".join(map(str, make_initial_bits(i)))
                                               for i in range(NUM_INPUTS)],
              **noise_fidelity_dict}).to_csv(os.path.join(RESULTS, "fidelity_per_input.csv"), index=False)

# ---------------------------------------------------------
# 8. Fig12: fidelity for each of the 32 input configurations (TQE format)
# ---------------------------------------------------------
plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
    "mathtext.fontset": "stix",
    "font.size": 8,
    "axes.labelsize": 8,
    "xtick.labelsize": 8,
    "ytick.labelsize": 8,
    "legend.fontsize": 7.5,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
})

style = {   # display name, color, marker
    "PhaseDamping":      ("Phase damping",      "#D62728", "s"),
    "AmplitudeDamping":  ("Amplitude damping",  "#2CA02C", "^"),
    "ThermalRelaxation": ("Thermal relaxation", "#9467BD", "D"),
    "Depolarizing":      ("Depolarizing",       "#FF7F0E", "o"),
}

input_indices = np.arange(1, NUM_INPUTS + 1)

# One-column width in the TQE template = 85.29 mm = 3.36 in
fig, ax = plt.subplots(figsize=(3.36, 2.45))
ax.plot(input_indices, np.ones(NUM_INPUTS), color="black", ls="--", lw=0.9,
        label="Ideal (no noise)")
for name in style:                       # fixed legend order
    label, color, marker = style[name]
    ax.plot(input_indices, noise_fidelity_dict[name], color=color, marker=marker,
            ms=2.6, lw=0.9, label=label)

ax.set_xlabel(r"Input configuration index $i$")
ax.set_ylabel(r"State fidelity $F$")
ax.set_xlim(0.5, NUM_INPUTS + 0.5)
ax.set_xticks([1, 8, 16, 24, 32])
ax.set_ylim(0.70, 1.02)                  # axis starts at 0.70 (stated in the caption)
ax.set_yticks(np.arange(0.70, 1.01, 0.05))
ax.grid(True, linewidth=0.3, alpha=0.6)
for s in ["top", "right"]:
    ax.spines[s].set_visible(False)
ax.legend(ncol=2, loc="lower center", bbox_to_anchor=(0.5, 1.0), frameon=False,
          handlelength=2.0, columnspacing=1.0, labelspacing=0.25)

plt.tight_layout(pad=0.2)
plt.savefig(os.path.join(RESULTS, "Fig12.pdf"), bbox_inches="tight", pad_inches=0.02)    # use this file in LaTeX
plt.savefig(os.path.join(RESULTS, "Fig12_preview.png"), dpi=300, bbox_inches="tight", pad_inches=0.02)
plt.show()
