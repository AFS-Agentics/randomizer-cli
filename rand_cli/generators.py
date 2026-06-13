"""
Random data generators for the `rand` CLI tool.

Each generator is a standalone function that returns a string
suitable for printing directly to stdout.
"""

import uuid
import secrets
import string
import random
import struct
import hashlib


# ──────────────────────────────────────────────
# Password
# ──────────────────────────────────────────────

def password(length: int = 20, *, 
             no_symbols: bool = False,
             no_numbers: bool = False,
             no_uppercase: bool = False,
             no_lowercase: bool = False) -> str:
    """Generate a cryptographically secure random password."""
    chars = ""
    if not no_lowercase:
        chars += string.ascii_lowercase
    if not no_uppercase:
        chars += string.ascii_uppercase
    if not no_numbers:
        chars += string.digits
    if not no_symbols:
        chars += string.punctuation

    if not chars:
        chars = string.ascii_letters + string.digits

    # Ensure at least one char from each enabled category
    pwd = []
    if not no_lowercase:
        pwd.append(secrets.choice(string.ascii_lowercase))
    if not no_uppercase:
        pwd.append(secrets.choice(string.ascii_uppercase))
    if not no_numbers:
        pwd.append(secrets.choice(string.digits))
    if not no_symbols:
        pwd.append(secrets.choice(string.punctuation))

    remaining = length - len(pwd)
    if remaining > 0:
        pwd.extend(secrets.choice(chars) for _ in range(remaining))

    # Shuffle so the guaranteed chars aren't always first
    secrets.SystemRandom().shuffle(pwd)
    return "".join(pwd)


# ──────────────────────────────────────────────
# UUID
# ──────────────────────────────────────────────

def generate_uuid(version: int = 4, *, uppercase: bool = False) -> str:
    """Generate a UUID string."""
    vers = {
        1: lambda: str(uuid.uuid1()),
        3: lambda: str(uuid.uuid3(uuid.NAMESPACE_DNS, "example.com")),
        4: lambda: str(uuid.uuid4()),
        5: lambda: str(uuid.uuid5(uuid.NAMESPACE_DNS, "example.com")),
    }
    # uuid7() is available in Python 3.14+
    if hasattr(uuid, "uuid7"):
        vers[7] = lambda: str(uuid.uuid7())  # type: ignore[attr-defined]
    if version not in vers:
        raise ValueError(f"Unsupported UUID version: {version} (supported: 1, 3, 4, 5, 7)")
    result = vers[version]()
    return result.upper() if uppercase else result


# ──────────────────────────────────────────────
# Integer
# ──────────────────────────────────────────────

def random_int(min_val: int = 0, max_val: int = 100, *, 
               count: int = 1, unique: bool = False) -> list[int]:
    """Generate random integers in range [min_val, max_val]."""
    if min_val > max_val:
        min_val, max_val = max_val, min_val

    if unique:
        population = count * 2  # fudge factor
        pool_size = abs(max_val - min_val) + 1
        if count > pool_size:
            raise ValueError(
                f"Cannot generate {count} unique integers in range "
                f"[{min_val}, {max_val}] (only {pool_size} values)"
            )
        return random.sample(range(min_val, max_val + 1), count)

    return [random.randint(min_val, max_val) for _ in range(count)]


# ──────────────────────────────────────────────
# Float
# ──────────────────────────────────────────────

def random_float(min_val: float = 0.0, max_val: float = 1.0, *,
                 count: int = 1, decimals: int | None = None) -> list[float]:
    """Generate random floats in range [min_val, max_val]."""
    if min_val > max_val:
        min_val, max_val = max_val, min_val

    vals = []
    for _ in range(count):
        v = random.uniform(min_val, max_val)
        if decimals is not None:
            v = round(v, decimals)
        vals.append(v)
    return vals


# ──────────────────────────────────────────────
# String
# ──────────────────────────────────────────────

STRING_CHARSETS = {
    "alphanumeric": string.ascii_letters + string.digits,
    "alpha": string.ascii_letters,
    "numeric": string.digits,
    "hex": string.hexdigits,
    "base64": string.ascii_letters + string.digits + "+/",
    "printable": string.printable.strip(),
    "ascii": string.ascii_letters + string.digits + string.punctuation,
}

def random_string(length: int = 16, *,
                  charset: str = "alphanumeric",
                  count: int = 1) -> list[str]:
    """Generate random strings from the specified charset."""
    if charset in STRING_CHARSETS:
        pool = STRING_CHARSETS[charset]
    else:
        pool = charset  # allow custom charset strings

    return ["".join(secrets.choice(pool) for _ in range(length)) for _ in range(count)]


# ──────────────────────────────────────────────
# Lorem Ipsum
# ──────────────────────────────────────────────

_LOREM_WORDS = [
    "lorem", "ipsum", "dolor", "sit", "amet", "consectetur",
    "adipiscing", "elit", "sed", "do", "eiusmod", "tempor",
    "incididunt", "ut", "labore", "et", "dolore", "magna", "aliqua",
    "enim", "ad", "minim", "veniam", "quis", "nostrud",
    "exercitation", "ullamco", "laboris", "nisi", "ut", "aliquip",
    "ex", "ea", "commodo", "consequat", "duis", "aute", "irure",
    "reprehenderit", "voluptate", "velit", "esse", "cillum", "eu",
    "fugiat", "nulla", "pariatur", "excepteur", "sint", "occaecat",
    "cupidatat", "non", "proident", "sunt", "culpa", "qui", "officia",
    "deserunt", "mollit", "anim", "id", "est", "laborum",
]

def lorem_ipsum(*, paragraphs: int = 1, words: int | None = None,
                sentences: int | None = None) -> str:
    """Generate lorem ipsum text."""
    if words is not None:
        # Generate exactly N words
        chosen = [secrets.choice(_LOREM_WORDS) for _ in range(words)]
        return " ".join(chosen) + "."

    if sentences is not None:
        parts = []
        for _ in range(sentences):
            n = random.randint(5, 15)
            chosen = [secrets.choice(_LOREM_WORDS) for _ in range(n)]
            sentence = " ".join(chosen)
            sentence = sentence[0].upper() + sentence[1:] + "."
            parts.append(sentence)
        return " ".join(parts)

    # Generate paragraphs
    result = []
    for _ in range(paragraphs):
        n_sentences = random.randint(3, 8)
        sentences_text = []
        for _ in range(n_sentences):
            n_words = random.randint(5, 15)
            chosen = [secrets.choice(_LOREM_WORDS) for _ in range(n_words)]
            sentence = " ".join(chosen)
            sentence = sentence[0].upper() + sentence[1:] + "."
            sentences_text.append(sentence)
        result.append(" ".join(sentences_text))
    return "\n\n".join(result)


# ──────────────────────────────────────────────
# Hex / Bytes
# ──────────────────────────────────────────────

def random_hex(bytes_count: int = 16, *, 
               separator: str = "", uppercase: bool = False) -> str:
    """Generate a random hex string from N bytes."""
    raw = secrets.token_hex(bytes_count)
    if separator:
        # Insert separator every 2 hex chars (i.e., every byte)
        parts = [raw[i:i+2] for i in range(0, len(raw), 2)]
        result = separator.join(parts)
    else:
        result = raw
    return result.upper() if uppercase else result


# ──────────────────────────────────────────────
# Choice
# ──────────────────────────────────────────────

def random_choice(items: list[str], *,
                  count: int = 1, unique: bool = False) -> list[str]:
    """Pick random items from a list."""
    if not items:
        raise ValueError("Cannot pick from an empty list")
    if unique:
        if count > len(items):
            raise ValueError(
                f"Cannot pick {count} unique items from {len(items)} items"
            )
        return random.sample(items, count)
    return [random.choice(items) for _ in range(count)]


# ──────────────────────────────────────────────
# Shuffle
# ──────────────────────────────────────────────

def shuffle(items: list[str]) -> list[str]:
    """Shuffle items and return them."""
    result = items[:]
    random.shuffle(result)
    return result


# ──────────────────────────────────────────────
# MAC Address
# ──────────────────────────────────────────────

def mac_address(format: str = "linux") -> str:
    """Generate a random MAC address.

    Formats:
        linux  → aa:bb:cc:dd:ee:ff
        cisco  → aaaa.bbbb.cccc
        windows → AA-BB-CC-DD-EE-FF
        freebsd → aa:bb:cc:dd:ee:ff (same as linux)
    """
    octets = [random.randint(0x00, 0xFF) for _ in range(6)]
    # Set locally administered unicast bit
    octets[0] = (octets[0] & 0xFE) | 0x02

    fmt = format.lower()
    if fmt in ("linux", "freebsd"):
        return ":".join(f"{o:02x}" for o in octets)
    elif fmt == "cisco":
        h = "".join(f"{o:02x}" for o in octets)
        return f"{h[0:4]}.{h[4:8]}.{h[8:12]}"
    elif fmt == "windows":
        return "-".join(f"{o:02X}" for o in octets)
    else:
        raise ValueError(f"Unknown MAC format: {format} (supported: linux, cisco, windows, freebsd)")


# ──────────────────────────────────────────────
# Color
# ──────────────────────────────────────────────

def color(format: str = "hex") -> str:
    """Generate a random color.

    Formats:
        hex        → #A3F0B2
        rgb        → rgb(163, 240, 178)
        hsl        → hsl(130, 72%, 79%)
    """
    r = random.randint(0, 255)
    g = random.randint(0, 255)
    b = random.randint(0, 255)

    fmt = format.lower()
    if fmt == "hex":
        return f"#{r:02X}{g:02X}{b:02X}"
    elif fmt == "rgb":
        return f"rgb({r}, {g}, {b})"
    elif fmt == "hsl":
        # Simplified RGB → HSL conversion
        r_norm, g_norm, b_norm = r / 255.0, g / 255.0, b / 255.0
        cmax = max(r_norm, g_norm, b_norm)
        cmin = min(r_norm, g_norm, b_norm)
        delta = cmax - cmin

        # Hue
        if delta == 0:
            h = 0
        elif cmax == r_norm:
            h = 60 * (((g_norm - b_norm) / delta) % 6)
        elif cmax == g_norm:
            h = 60 * (((b_norm - r_norm) / delta) + 2)
        else:
            h = 60 * (((r_norm - g_norm) / delta) + 4)
        if h < 0:
            h += 360

        # Lightness
        l = (cmax + cmin) / 2

        # Saturation
        if delta == 0:
            s = 0
        else:
            s = delta / (1 - abs(2 * l - 1))

        return f"hsl({round(h)}, {round(s * 100)}%, {round(l * 100)}%)"
    else:
        raise ValueError(f"Unknown color format: {format}")


# ──────────────────────────────────────────────
# Token (crypto-safe random string)
# ──────────────────────────────────────────────

def token(bytes_count: int = 32, *, url: bool = False) -> str:
    """Generate a cryptographically secure token.

    If url=True, uses URL-safe base64 encoding (no padding).
    Otherwise returns hex.
    """
    raw = secrets.token_bytes(bytes_count)
    if url:
        import base64
        return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")
    return raw.hex()


# ──────────────────────────────────────────────
# Weighted choice
# ──────────────────────────────────────────────

def weighted_choice(items: list[str], weights: list[float]) -> str:
    """Pick an item based on weights."""
    if len(items) != len(weights):
        raise ValueError("Items and weights must have the same length")
    return random.choices(items, weights=weights, k=1)[0]
