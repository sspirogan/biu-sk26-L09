"""Inject deterministic character-level or word-level noise into UTF-8 text."""

import argparse
import pathlib
import random
import re
import sys

QWERTY_NEIGHBORS: dict[str, str] = {
    "a": "qwsz", "b": "vghn", "c": "xdfv", "d": "serfcx", "e": "wsdr",
    "f": "drtgvc", "g": "ftyhbv", "h": "gyujnb", "i": "ujko", "j": "huikmn",
    "k": "jiolm", "l": "kop", "m": "njk", "n": "bhjm", "o": "iklp",
    "p": "ol", "q": "wa", "r": "edft", "s": "awedxz", "t": "rfgy",
    "u": "yhji", "v": "cfgb", "w": "qase", "x": "zsdc", "y": "tghu",
    "z": "asx",
}

UNRELATED_WORDS: tuple[str, ...] = (
    "acorn", "anchovy", "anvil", "apricot", "balloon", "bamboo", "banjo",
    "barnacle", "beetle", "bison", "blanket", "blizzard", "bonsai", "boulder",
    "broccoli", "bucket", "butterfly", "cactus", "camel", "canoe", "carousel",
    "carrot", "caterpillar", "cello", "chimney", "cinnamon", "clam", "compass",
    "confetti", "coral", "cricket", "croissant", "daisy", "dolphin", "donkey",
    "dragonfly", "duckling", "emerald", "espresso", "feather", "flamingo",
    "flute", "fossil", "fountain", "gazelle", "giraffe", "glacier", "gondola",
    "grapefruit", "hammock", "hedgehog", "hibiscus", "hurricane", "icicle",
    "iguana", "jacket", "jasmine", "jellyfish", "kayak", "kettle", "koala",
    "lantern", "lavender", "lemonade", "lighthouse", "llama", "lobster",
    "magnet", "mango", "marble", "meadow", "meteor", "muffin", "mushroom",
    "narwhal", "nectarine", "noodle", "octopus", "olive", "orchid", "origami",
    "ostrich", "otter", "pancake", "papaya", "parrot", "pebble", "pelican",
    "penguin", "pickle", "pineapple", "platypus", "popcorn", "pretzel",
    "pumpkin", "puzzle", "raccoon", "radish", "rainbow", "raspberry", "sailboat",
    "sandcastle", "sardine", "seashell", "snowflake", "spaghetti", "squirrel",
    "starfish", "strawberry", "sunflower", "tangerine", "teapot", "telescope",
    "thunder", "tomato", "tortoise", "trampoline", "trombone", "tulip",
    "umbrella", "unicorn", "velvet", "violin", "volcano", "walnut", "walrus",
    "waterfall", "watermelon", "whale", "windmill", "xylophone", "zebra",
)

WORD_RE = re.compile(r"([A-Za-z]+(?:'[A-Za-z]+)?)")


def _validate_level(level: float) -> None:
    if not 0.0 <= level <= 1.0:
        raise ValueError(f"level must be between 0.0 and 1.0, got {level}")


def _match_case(template: str, word: str) -> str:
    if template.isupper() and len(template) > 1:
        return word.upper()
    if template[:1].isupper():
        return word.capitalize()
    return word


def char_noise(text: str, level: float, seed: int) -> str:
    """Affect a fraction of letters via neighbor replacement, deletion, or swap."""
    _validate_level(level)
    if level == 0.0 or not text:
        return text

    rng = random.Random(seed)
    letter_indices = [i for i, ch in enumerate(text) if ch.lower() in QWERTY_NEIGHBORS]
    k = round(len(letter_indices) * level)
    targets = set(rng.sample(letter_indices, k))

    out: list[str] = []
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if i in targets:
            ops = ["replace", "delete"]
            if i + 1 < n and text[i + 1].isalpha():
                ops.append("swap")
            op = rng.choice(ops)
            if op == "replace":
                repl = rng.choice(QWERTY_NEIGHBORS[ch.lower()])
                out.append(repl.upper() if ch.isupper() else repl)
                i += 1
            elif op == "delete":
                i += 1
            else:
                out.append(text[i + 1])
                out.append(ch)
                i += 2
        else:
            out.append(ch)
            i += 1
    return "".join(out)


def word_noise(text: str, level: float, seed: int) -> str:
    """Replace a fraction of words with unrelated English words, keeping punctuation."""
    _validate_level(level)
    if level == 0.0 or not text:
        return text

    rng = random.Random(seed)
    parts = WORD_RE.split(text)
    word_positions = [idx for idx in range(1, len(parts), 2) if parts[idx]]
    k = round(len(word_positions) * level)
    targets = rng.sample(word_positions, k)

    for idx in targets:
        orig = parts[idx]
        candidate = rng.choice(UNRELATED_WORDS)
        while candidate == orig.lower():
            candidate = rng.choice(UNRELATED_WORDS)
        parts[idx] = _match_case(orig, candidate)
    return "".join(parts)


def main() -> None:
    """Run CLI for injecting character or word noise into a UTF-8 text file."""
    parser = argparse.ArgumentParser(description="Inject deterministic text noise.")
    parser.add_argument("file", type=pathlib.Path, help="Input UTF-8 text file")
    parser.add_argument("--type", choices=("char", "word"), required=True, help="Noise type")
    parser.add_argument("--level", type=float, default=0.2, help="Noise fraction in [0.0, 1.0]")
    parser.add_argument("--seed", type=int, default=42, help="Random seed")
    args = parser.parse_args()

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    text = args.file.read_text(encoding="utf-8")
    fn = char_noise if args.type == "char" else word_noise
    result = fn(text, args.level, args.seed)
    sys.stdout.write(result if result.endswith("\n") else f"{result}\n")


if __name__ == "__main__":
    main()
