"""
Exact functional verification of the proposed 1-bit Clifford+T QALU.

The script
  1. loads the Quirk circuit from ../circuit/qalu_1bit_clifford_t.json,
  2. computes the exact 64x64 unitary matrix with Qiskit,
  3. checks that each of the 32 valid inputs (ancilla = |0>) is mapped to a single
     computational-basis state with no relative phase,
  4. prints the truth table in the column order used in the paper and saves it to
     ../results/truth_table.csv.

Qubit order (top to bottom in Quirk): A, B, Cin, S1, Ancilla, S2.
"""

import csv
import itertools
import json
import os

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator

HERE = os.path.dirname(os.path.abspath(__file__))
CIRCUIT_FILE = os.path.join(HERE, "..", "circuit", "qalu_1bit_clifford_t.json")
OUT_FILE = os.path.join(HERE, "..", "results", "truth_table.csv")

with open(CIRCUIT_FILE, encoding="utf-8") as f:
    cols = json.load(f)["cols"]

ONE_QUBIT = {"H": "h", "Z^¼": "t", "Z^-¼": "tdg", "Z^½": "s", "Z^-½": "sdg"}

qc = QuantumCircuit(6)
for col in cols:
    controls = [q for q, g in enumerate(col) if g == "•"]
    for q, g in enumerate(col):
        if g in ONE_QUBIT:
            getattr(qc, ONE_QUBIT[g])(q)
    for q, g in enumerate(col):
        if g == "X":
            if controls:
                qc.mcx(controls, q)
            else:
                qc.x(q)

U = Operator(qc).data  # exact unitary; qubit 0 (A) is the least significant bit

ok, phases, rows = True, set(), []
for A, B, Cin, S1, S2 in itertools.product((0, 1), repeat=5):
    i = A | (B << 1) | (Cin << 2) | (S1 << 3) | (S2 << 5)  # ancilla (qubit 4) = 0
    column = U[:, i]
    k = int(np.argmax(np.abs(column)))
    ok &= bool(np.isclose(abs(column[k]), 1.0))
    phases.add(complex(np.round(column[k], 9)))
    out = [(k >> q) & 1 for q in range(6)]
    rows.append([A, B, Cin, S1, S2] + out)

print("Number of valid inputs checked:", len(rows))
print("Every input mapped to one basis state:", ok)
print("Phases of the outputs:", phases)

header = ["A", "B", "Cin", "S1", "S2",
          "A_out", "Out", "Cin_out", "Carry", "Borrow", "S2_out"]
print("\n" + " ".join(f"{h:>7}" for h in header))
for r in rows:
    print(" ".join(f"{v:>7}" for v in r))

os.makedirs(os.path.dirname(OUT_FILE), exist_ok=True)
with open(OUT_FILE, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(header)
    w.writerows(rows)
print(f"\nTruth table saved to {os.path.normpath(OUT_FILE)}")
