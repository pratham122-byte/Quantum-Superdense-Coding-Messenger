from quantum_messenger.quantum_core import run_symbol, transmit_text

def main():
    print("=" * 58)
    print("QUANTUM SUPERDENSE CODING MESSENGER - CLI DEMO")
    print("=" * 58)

    print("\n1) Verify all four two-bit messages")
    for symbol in ["00", "01", "10", "11"]:
        result = run_symbol(symbol, shots=512)
        print(f"Alice: {symbol} | Bob counts: {result['counts']} | "
              f"Accuracy: {result['accuracy'] * 100:.1f}%")

    message = "HELLO"
    result = transmit_text(message, shots=256)
    print("\n2) End-to-end text message")
    print(f"Alice: {result['original']}")
    print(f"Bob:   {result['decoded']}")
    print(f"2-bit packets: {result['packets']}")
    print(f"Transmitted qubits: {result['transmitted_qubits']}")
    print(f"Classical bits represented: {result['classical_bits']}")
    print(f"Successful: {result['success']}")

if __name__ == "__main__":
    main()
