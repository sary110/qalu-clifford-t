# Fault-Tolerant Quantum ALU (QALU) Using Clifford+T Gates

This repository contains the circuit and the simulation scripts that accompany the paper
*"[Resource-Aware Design of Scalable Quantum Arithmetic Logic Unit in the Clifford+T Framework]"* (submitted to IEEE Transactions on Quantum Engineering).

## Open the circuit in Quirk

The Clifford+T realization of the proposed 1-bit QALU (Fig. 5 of the paper) can be opened
directly in the Quirk simulator:

**[Open the 1-bit QALU in Quirk]( https://algassert.com/quirk#circuit={%22cols%22:[[%22Z^-%C2%BD%22,1,1,%22H%22,%22H%22],[1,1,%22X%22,1,%22%E2%80%A2%22],[%22%E2%80%A2%22,1,1,%22X%22],[%22%E2%80%A2%22,1,1,1,%22X%22],[1,1,%22Z^-%C2%BC%22,%22Z^%C2%BC%22,%22Z^%C2%BC%22],[%22%E2%80%A2%22,1,1,1,%22X%22],[1,1,%22X%22,1,%22%E2%80%A2%22],[%22%E2%80%A2%22,1,1,%22X%22],[1,1,1,%22Z^-%C2%BD%22,%22Z^%C2%BD%22],[1,%22%E2%80%A2%22,1,1,%22X%22],[1,1,%22X%22,%22%E2%80%A2%22],[1,%22X%22,1,%22%E2%80%A2%22],[1,%22Z^%C2%BC%22,%22Z^%C2%BC%22,1,%22Z^-%C2%BC%22],[1,%22X%22,1,%22%E2%80%A2%22],[1,1,%22X%22,%22%E2%80%A2%22],[1,%22%E2%80%A2%22,1,1,%22X%22],[1,%22X%22,%22%E2%80%A2%22],[%22%E2%80%A2%22,%22X%22],[1,%22Z^%C2%BD%22],[1,%22%E2%80%A2%22,1,%22X%22],[1,%22%E2%80%A2%22,1,1,%22X%22],[1,1,1,%22Z^-%C2%BC%22,%22Z^-%C2%BC%22],[1,%22%E2%80%A2%22,1,1,%22X%22],[1,%22%E2%80%A2%22,1,%22X%22],[1,1,1,%22H%22,%22H%22],[1,%22%E2%80%A2%22,1,%22X%22],[1,%22H%22,1,%22Z^%C2%BC%22],[1,%22%E2%80%A2%22,1,1,1,%22X%22],[1,%22%E2%80%A2%22,1,%22X%22],[1,%22Z^%C2%BC%22,1,%22Z^-%C2%BC%22,1,%22Z^-%C2%BC%22],[1,%22%E2%80%A2%22,1,%22X%22],[1,%22%E2%80%A2%22,1,1,1,%22X%22],[1,1,1,%22X%22,1,%22%E2%80%A2%22],[1,%22X%22,1,%22%E2%80%A2%22],[1,%22Z^%C2%BC%22,1,%22Z^-%C2%BC%22,1,%22Z^%C2%BC%22],[1,%22X%22,1,%22%E2%80%A2%22],[1,%22H%22],[1,%22%E2%80%A2%22,1,%22X%22]],%22init%22:[1,1,1,1,0,1]})**

The same link is stored in [`circuit/quirk_link.txt`](circuit/quirk_link.txt), and the circuit
itself is stored in Quirk JSON format in
[`circuit/qalu_1bit_clifford_t.json`](circuit/qalu_1bit_clifford_t.json).

Qubit order (top to bottom): `A`, `B`, `Cin`, `S1`, `Ancilla` (initialized to |0>), `S2`.

| Resource | Value |
|---|---|
| Qubits | 6 (5 functional inputs + 1 ancilla) |
| T-count | 15 |
| T-depth | 6 |
| CNOT gates | 27 |
| Single-qubit gates | 25 |
| Garbage outputs | 0 |

## Contents

```
circuit/
  qalu_1bit_clifford_t.json   Quirk circuit of the 1-bit QALU (Clifford+T)
  quirk_link.txt              Link that opens the circuit in Quirk
scripts/
  verify_circuit.py           Exact unitary check and truth table (Table "Truth table" in the paper)
  qalu_noise_simulation.py    Qiskit Aer noise analysis (fidelity table and Fig. 12)
  fig8_bar.py                 Fig. 8 (1-bit comparison)
  fig9_scaling.py             Fig. 9 (n-bit scaling)
results/
  truth_table.csv             Output of verify_circuit.py
  fidelity_summary.csv        Average fidelity per noise model
  fidelity_per_input.csv      Fidelity for each of the 32 inputs
  Fig12.pdf                   Fidelity profile (Fig. 12)
```

## Reproducing the results

```bash
pip install -r requirements.txt
cd scripts
python verify_circuit.py          # unitary check + truth table
python qalu_noise_simulation.py   # noise analysis + Fig. 12
```

Expected output of `verify_circuit.py`:

```
Number of valid inputs checked: 32
Every input mapped to one basis state: True
Phases of the outputs: {(1+0j)}
```

Expected average state fidelities from `qalu_noise_simulation.py`
(T1 = 110 us, T2 = 85 us, t1q = 35 ns, t2q = 280 ns, P1q = 1.5e-3, P2q = 1.2e-2):

| Noise model | Average state fidelity |
|---|---|
| Depolarizing | 0.7609 |
| Amplitude damping | 0.9378 |
| Phase damping | 0.9764 |
| Thermal relaxation | 0.9110 |

The density-matrix simulation is deterministic, so repeated runs give the same values.
The results were produced with qiskit 2.6.3 and qiskit-aer 0.18.4.

## License

MIT License (see [`LICENSE`](LICENSE)).

