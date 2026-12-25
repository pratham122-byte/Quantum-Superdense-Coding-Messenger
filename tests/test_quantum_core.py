from quantum_messenger.quantum_core import run_symbol
from quantum_messenger.text_codec import text_to_pairs, pairs_to_text

def test_all_four_symbols_decode_ideally():
    for symbol in ["00", "01", "10", "11"]:
        result = run_symbol(symbol, shots=128)
        assert result["accuracy"] == 1.0
        assert result["counts"] == {symbol: 128}

def test_text_codec_round_trip():
    original = "HELLO"
    assert pairs_to_text(text_to_pairs(original)) == original

def test_eve_measurement_is_present():
    result = run_symbol("10", shots=256, eve_intercepts=True)
    assert sum(result["eve_counts"].values()) == 256
    assert set(result["eve_counts"]).issubset({"0", "1"})
