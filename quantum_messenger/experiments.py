from __future__ import annotations
import pandas as pd
from .quantum_core import run_symbol

SYMBOLS = ["00", "01", "10", "11"]

def run_eve_experiment(shots: int = 2048) -> pd.DataFrame:
    rows = []
    for symbol in SYMBOLS:
        result = run_symbol(symbol, shots=shots, eve_intercepts=True)
        rows.append({
            "Alice message": symbol,
            "Bob exact accuracy (%)": round(result["accuracy"] * 100, 2),
            "Bob bit error rate (%)": round(result["bit_error_rate"] * 100, 2),
            "Eve measured 0 (%)": round(result["eve_counts"].get("0", 0) / shots * 100, 2),
            "Eve measured 1 (%)": round(result["eve_counts"].get("1", 0) / shots * 100, 2),
        })
    return pd.DataFrame(rows)

def run_noise_sweep(shots: int = 1024,
                    cx_levels: list[float] | None = None,
                    readout_error: float = 0.0) -> pd.DataFrame:
    if cx_levels is None:
        cx_levels = [0.0, 0.01, 0.03, 0.05, 0.08, 0.10, 0.15]
    rows = []
    for level in cx_levels:
        total_correct = 0
        total_bits_wrong = 0
        total_shots = 0
        for symbol in SYMBOLS:
            result = run_symbol(symbol, shots=shots, cx_error=level,
                                readout_error=readout_error)
            total_correct += result["correct"]
            total_bits_wrong += result["bit_error_rate"] * 2 * shots
            total_shots += shots
        rows.append({
            "CX depolarizing probability (%)": level * 100,
            "Exact message accuracy (%)": total_correct / total_shots * 100,
            "Bit error rate (%)": total_bits_wrong / (2 * total_shots) * 100,
        })
    return pd.DataFrame(rows)
