# Quantum Superdense Coding Messenger (Advanced)

A local Streamlit application demonstrating Superdense Coding with Qiskit Aer:
- Alice-to-Bob text messenger
- Bell-pair preparation and two-bit encoding
- Eve interception experiment
- Depolarizing-gate and readout-noise sweep
- CSV export and automated tests

**Important:** This is a simulator-based educational demonstration, not a secure messaging product or a real quantum network.

## Requirements
- Windows 10/11, macOS, or Linux
- Python 3.10–3.12 recommended
- Internet connection for the first package installation

## Windows setup (PowerShell)
```powershell
cd quantum_superdense_messenger
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```
If `py -3.11` is unavailable, use `python -m venv .venv` with an installed supported Python version.

## Run tests
```powershell
pytest -q
```

## Run a command-line demo
```powershell
python main.py
```

## Project structure
```text
quantum_superdense_messenger/
├── app.py
├── main.py
├── requirements.txt
├── README.md
├── quantum_messenger/
│   ├── __init__.py
│   ├── quantum_core.py
│   ├── experiments.py
│   └── text_codec.py
└── tests/
    └── test_quantum_core.py
```

## How the protocol works
1. Prepare a Bell pair: H on Alice's qubit, then CNOT from Alice to Bob.
2. Encode two classical bits on Alice's qubit: 00=I, 01=X, 10=Z, 11=X then Z.
3. Send Alice's qubit to Bob (simulated).
4. Bob decodes with CNOT followed by H, then measures both qubits.

The Qiskit count strings are displayed in classical-bit order (highest index first), so the core reverses the two-character result to recover the protocol's `q0q1` message convention.

For an ASCII character, its 8 bits are split into four 2-bit symbols. Each symbol uses a Bell pair and one transmitted qubit in this protocol. The Bell pair must already have been shared; the entanglement-distribution cost is not counted as part of the message transmission stage.

## Interpreting experiments
- Ideal mode should decode all four two-bit symbols exactly (up to shot sampling; the ideal circuit is deterministic).
- Eve's computational-basis measurement of Alice's travelling qubit is 50/50 in the ideal model, independent of the encoded symbol. It disturbs the shared state and causes Bob's complete two-bit result to be wrong in a fraction of runs.
- The noise sweep is a model, not a prediction of any particular physical quantum device. More noise generally increases the bit error rate, but finite-shot results can fluctuate.
