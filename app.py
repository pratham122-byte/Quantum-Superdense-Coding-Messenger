from __future__ import annotations

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from quantum_messenger.quantum_core import run_symbol, transmit_text, build_superdense_circuit
from quantum_messenger.experiments import run_eve_experiment, run_noise_sweep

st.set_page_config(page_title="Quantum Superdense Messenger",
                   page_icon="⚛️", layout="wide")

st.title("⚛️ Quantum Superdense Coding Messenger")
st.caption("Advanced quantum communication simulator | Python + Qiskit Aer")

with st.sidebar:
    st.header("Experiment settings")
    shots = st.select_slider("Shots per symbol", options=[128, 256, 512, 1024, 2048, 4096], value=512)
    st.markdown("---")
    st.info("All experiments run locally on your computer using Qiskit Aer. No quantum hardware account is required.")

tab1, tab2, tab3, tab4 = st.tabs([
    "💬 Quantum Messenger", "🕵️ Eve Attack", "📉 Noise Analysis", "📘 Theory & Circuit"
])

with tab1:
    st.subheader("Alice sends a message to Bob")
    message = st.text_input("Enter a message (up to 80 characters)", value="HELLO QUANTUM")
    cx_noise = st.slider("CX depolarizing noise (%)", 0, 15, 0, 1) / 100
    readout_noise = st.slider("Readout error (%)", 0, 10, 0, 1) / 100

    if st.button("🚀 Send quantum message", type="primary"):
        try:
            with st.spinner("Preparing Bell pairs, encoding packets and simulating Bob's decoder..."):
                result = transmit_text(message, shots=shots, cx_error=cx_noise,
                                       readout_error=readout_noise)
            c1, c2, c3 = st.columns(3)
            c1.metric("Transmitted qubits", result["transmitted_qubits"])
            c2.metric("Classical bits represented", result["classical_bits"])
            c3.metric("Decoded correctly", "Yes" if result["success"] else "No")
            st.markdown("#### Message comparison")
            left, right = st.columns(2)
            left.success(f"Alice: {result['original']}")
            if result["success"]:
                right.success(f"Bob: {result['decoded']}")
            else:
                right.error(f"Bob: {result['decoded']}")
            st.write("**Encoded 2-bit packets:**", "  ".join(result["packets"]))
            st.write("**Decoded packets:**", "  ".join(result["decoded_packets"]))

            rows = []
            for packet, decoded, packet_result in zip(
                result["packets"], result["decoded_packets"], result["packet_results"]
            ):
                rows.append({
                    "Alice packet": packet,
                    "Bob decoded": decoded,
                    "Exact accuracy (%)": round(packet_result["accuracy"] * 100, 2),
                    "Bit error rate (%)": round(packet_result["bit_error_rate"] * 100, 2),
                })
            df = pd.DataFrame(rows)
            st.dataframe(df, use_container_width=True)
            st.download_button("Download packet results CSV",
                               df.to_csv(index=False).encode("utf-8"),
                               file_name="messenger_results.csv", mime="text/csv")
        except Exception as exc:
            st.error(f"Could not run the messenger: {exc}")

with tab2:
    st.subheader("Eavesdropper interception experiment")
    st.write("Eve measures Alice's travelling qubit in the computational (Z) basis before Bob decodes.")
    eve_shots = st.select_slider("Eve experiment shots per message",
                                 options=[256, 512, 1024, 2048, 4096], value=1024)
    if st.button("Run Eve interception experiment", type="primary"):
        with st.spinner("Running four intercepted-message experiments..."):
            eve_df = run_eve_experiment(shots=eve_shots)
        st.dataframe(eve_df, use_container_width=True)
        st.caption("Expected ideal-model behavior: Eve's local result is approximately 50/50 for every message. Bob's decoding is disturbed. Finite-shot values fluctuate.")
        fig, ax = plt.subplots()
        ax.bar(eve_df["Alice message"], eve_df["Bob exact accuracy (%)"])
        ax.set_ylim(0, 100)
        ax.set_ylabel("Bob exact-message accuracy (%)")
        ax.set_xlabel("Alice's two-bit message")
        ax.set_title("Effect of Eve's interception on Bob")
        st.pyplot(fig)
        plt.close(fig)
        st.download_button("Download Eve experiment CSV",
                           eve_df.to_csv(index=False).encode("utf-8"),
                           file_name="eve_experiment.csv", mime="text/csv")

with tab3:
    st.subheader("Quantum channel noise benchmark")
    st.write("The simulator adds depolarizing errors to CX gates and optionally adds readout errors.")
    sweep_shots = st.select_slider("Shots per message at each noise level",
                                   options=[128, 256, 512, 1024, 2048], value=512)
    sweep_readout = st.slider("Readout error during sweep (%)", 0, 10, 0, 1) / 100
    if st.button("Run noise sweep", type="primary"):
        with st.spinner("Benchmarking four messages at seven noise levels..."):
            noise_df = run_noise_sweep(shots=sweep_shots, readout_error=sweep_readout)
        st.dataframe(noise_df.round(2), use_container_width=True)
        fig, ax = plt.subplots()
        ax.plot(noise_df["CX depolarizing probability (%)"],
                noise_df["Exact message accuracy (%)"], marker="o", label="Exact accuracy")
        ax.plot(noise_df["CX depolarizing probability (%)"],
                noise_df["Bit error rate (%)"], marker="s", label="Bit error rate")
        ax.set_xlabel("CX depolarizing probability (%)")
        ax.set_ylabel("Percentage")
        ax.set_ylim(0, 100)
        ax.set_title("Communication performance under quantum gate noise")
        ax.grid(True, alpha=0.3)
        ax.legend()
        st.pyplot(fig)
        plt.close(fig)
        st.download_button("Download noise benchmark CSV",
                           noise_df.to_csv(index=False).encode("utf-8"),
                           file_name="noise_benchmark.csv", mime="text/csv")

with tab4:
    st.subheader("How Superdense Coding works")
    st.markdown("""
    **Step 1 – Shared entanglement:** Alice and Bob share a Bell pair:
    \(|\Phi^+\rangle = (|00\rangle + |11\rangle)/\sqrt{2}\).

    **Step 2 – Alice encodes two classical bits:**

    | Message | Alice's operation |
    |---|---|
    | 00 | I (do nothing) |
    | 01 | X |
    | 10 | Z |
    | 11 | X then Z |

    **Step 3 – Transmission:** Alice sends her one qubit to Bob. The Bell pair was shared before the message was selected.

    **Step 4 – Bob decodes:** Bob applies CNOT (Alice's qubit as control) and then Hadamard (Alice's qubit), and measures both qubits.
    """)
    st.markdown("#### Example circuit for message 11")
    circuit = build_superdense_circuit("11")
    st.code(circuit.draw(output="text").single_string(), language="text")
    st.warning("The simulator demonstrates the protocol's mathematics. It does not create a real quantum network or guarantee secure communication.")

st.markdown("---")
st.caption("MCA Advanced Project | Quantum Superdense Coding Messenger | Local simulation")
