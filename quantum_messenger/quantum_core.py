from __future__ import annotations

from collections import Counter
from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, depolarizing_error, ReadoutError

ENCODING_GATES = {
    "00": "I",
    "01": "X",
    "10": "Z",
    "11": "XZ",
}

def build_superdense_circuit(message_bits: str, eve_intercepts: bool = False) -> QuantumCircuit:
    """Build a 2-qubit superdense-coding circuit for one two-bit message.

    Qubit 0 belongs to Alice; qubit 1 belongs to Bob.
    If Eve intercepts, she measures Alice's travelling qubit in the Z basis
    before Bob performs Bell-basis decoding.
    """
    if message_bits not in ENCODING_GATES:
        raise ValueError("Message must be one of: 00, 01, 10, 11.")

    qc = QuantumCircuit(2, 3 if eve_intercepts else 2)
    qc.h(0)
    qc.cx(0, 1)
    qc.barrier()

    if message_bits[0] == "1":
        qc.z(0)
    if message_bits[1] == "1":
        qc.x(0)

    qc.barrier()
    if eve_intercepts:
        qc.measure(0, 2)  # Eve measures the travelling qubit; it remains collapsed.
    qc.barrier()

    qc.cx(0, 1)
    qc.h(0)
    qc.measure(0, 0)
    qc.measure(1, 1)
    return qc

def make_noise_model(cx_error: float = 0.0, readout_error: float = 0.0) -> NoiseModel | None:
    if not (0.0 <= cx_error <= 1.0 and 0.0 <= readout_error <= 1.0):
        raise ValueError("Noise probabilities must be between 0 and 1.")
    if cx_error == 0.0 and readout_error == 0.0:
        return None

    model = NoiseModel()
    if cx_error > 0:
        model.add_all_qubit_quantum_error(depolarizing_error(cx_error, 2), ["cx"])
    if readout_error > 0:
        # Symmetric readout flip probability for each measured qubit.
        model.add_all_qubit_readout_error(
            ReadoutError([[1 - readout_error, readout_error],
                          [readout_error, 1 - readout_error]])
        )
    return model

def run_symbol(message_bits: str, shots: int = 1024,
               cx_error: float = 0.0, readout_error: float = 0.0,
               eve_intercepts: bool = False) -> dict:
    if shots < 1:
        raise ValueError("shots must be at least 1.")

    circuit = build_superdense_circuit(message_bits, eve_intercepts=eve_intercepts)
    noise_model = make_noise_model(cx_error, readout_error)
    simulator = AerSimulator(noise_model=noise_model) if noise_model else AerSimulator()
    compiled = transpile(circuit, simulator, optimization_level=0)
    result = simulator.run(compiled, shots=shots).result()
    raw_counts = result.get_counts(compiled)

    bob_counts: Counter[str] = Counter()
    eve_counts: Counter[str] = Counter()
    for raw_key, count in raw_counts.items():
        # Classical register bits are printed c[n-1]...c[0].
        compact = raw_key.replace(" ", "")
        bob_bits = compact[-2:][::-1]  # convert to protocol q0q1 order
        bob_counts[bob_bits] += count
        if eve_intercepts:
            eve_counts[compact[0]] += count

    correct = bob_counts.get(message_bits, 0)
    output = {
        "message": message_bits,
        "counts": dict(sorted(bob_counts.items())),
        "shots": shots,
        "correct": correct,
        "accuracy": correct / shots,
        "bit_error_rate": _bit_error_rate(message_bits, bob_counts, shots),
        "circuit": circuit,
        "eve_counts": dict(sorted(eve_counts.items())),
    }
    return output

def _bit_error_rate(expected: str, counts: Counter[str], shots: int) -> float:
    wrong_bits = 0
    for observed, count in counts.items():
        wrong_bits += sum(a != b for a, b in zip(expected, observed)) * count
    return wrong_bits / (2 * shots)

def transmit_text(message: str, shots: int = 256,
                  cx_error: float = 0.0, readout_error: float = 0.0) -> dict:
    from .text_codec import text_to_pairs, validate_message, pairs_to_text

    validate_message(message)
    packets = text_to_pairs(message)
    decoded_packets: list[str] = []
    packet_results = []
    for packet in packets:
        result = run_symbol(packet, shots=shots, cx_error=cx_error,
                            readout_error=readout_error)
        # Majority-vote decoder for each 2-bit packet.
        decoded = max(result["counts"], key=result["counts"].get)
        decoded_packets.append(decoded)
        packet_results.append(result)

    decoded_text = pairs_to_text(decoded_packets)
    return {
        "original": message,
        "decoded": decoded_text,
        "packets": packets,
        "decoded_packets": decoded_packets,
        "packet_results": packet_results,
        "transmitted_qubits": len(packets),
        "classical_bits": len(packets) * 2,
        "success": decoded_text == message,
    }
