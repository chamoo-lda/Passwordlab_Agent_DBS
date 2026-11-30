from itertools import product
import subprocess
from pathlib import Path
from .config import DATA_DIR, BRUTE_ALPHABET, BRUTE_MAX_LENGTH

def dictionary_candidates(path: Path | None = None):
    """Yield candidates from the supplied synthetic wordlist."""
    source = path or (DATA_DIR / "synthetic_dictionary.txt")
    with source.open("r", encoding="utf-8") as handle:
        for line in handle:
            candidate = line.strip()
            if candidate and len(candidate) <= 32:
                yield candidate

def bounded_bruteforce_candidates():
    """Generate a deliberately tiny, bounded candidate space."""
    for length in range(1, BRUTE_MAX_LENGTH + 1):
        for chars in product(BRUTE_ALPHABET, repeat=length):
            yield "".join(chars)

def generate_bopscrk_wordlist(
    seed_words: list[str],
    output_filename: str = "custom_bopscrk_wordlist.txt",
    min_len: int = 3,
    max_len: int = 16,
    case: bool = True,
    leet: bool = True,
) -> Path:
    """Generate a smart custom wordlist using bopscrk based on seed words."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    output_path = DATA_DIR / output_filename

    if not seed_words:
        raise ValueError("At least one seed word is required for bopscrk wordlist generation.")

    words_arg = ",".join(seed_words)
    cmd = [
        "bopscrk",
        "-w", words_arg,
        "-o", str(output_path),
        "--min", str(min_len),
        "--max", str(max_len),
    ]
    if case:
        cmd.append("-c")
    if leet:
        cmd.append("-l")

    result = subprocess.run(cmd, capture_output=True, text=True, check=True)
    if not output_path.exists():
        raise RuntimeError(f"bopscrk failed to generate output file: {result.stderr}")
    return output_path
