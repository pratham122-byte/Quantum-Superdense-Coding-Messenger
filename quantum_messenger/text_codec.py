from __future__ import annotations

def text_to_pairs(message: str) -> list[str]:
    """Encode UTF-8 text as a sequence of 2-bit packets."""
    data = message.encode("utf-8")
    bits = "".join(f"{byte:08b}" for byte in data)
    return [bits[i:i + 2] for i in range(0, len(bits), 2)]

def pairs_to_text(pairs: list[str]) -> str:
    """Decode a sequence of 2-bit packets back into UTF-8 text."""
    bits = "".join(pairs)
    if len(bits) % 8:
        raise ValueError("The number of bits must be divisible by 8.")
    raw = bytes(int(bits[i:i + 8], 2) for i in range(0, len(bits), 8))
    return raw.decode("utf-8", errors="replace")

def validate_message(message: str, max_chars: int = 80) -> None:
    if not message:
        raise ValueError("Please enter a message.")
    if len(message) > max_chars:
        raise ValueError(f"Message is too long. Maximum length is {max_chars} characters.")
