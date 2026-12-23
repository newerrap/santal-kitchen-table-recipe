import os
import re

ENTRY_TEXT = """Santal 33, Kitchen-Table Edition — beginner DIY eau de parfum

Sandalwood-led, with iris and a leather whisper; cardamom/violet as light accents, leather/papyrus as traces. ~20% concentrate, 100.0 g batch, home materials.

Ingredients (g):
Sandalwood oil - 9.0
Iris absolute 10% - 3.0
Cedarwood Virginia oil - 2.5
Ambroxan, dissolved - 2.0
Cardamom oil - 1.0
Violet leaf absolute 10% - 0.8
Leather accord/birch tar trace - 1.0
Papyrus (cypriol) oil - 0.7
Perfumer's alcohol (ethanol) - 80.0
Total: 100.0 g

Steps:
1. Weigh alcohol into a clean bottle; it's your carrier.
2. Add sandalwood, cedarwood, ambroxan; swirl 20 seconds.
3. Add iris and violet leaf; swirl gently - delicate notes.
4. Add cardamom, leather accord, papyrus a drop at a time.
5. Cap, label, shake daily for week one.
6. Rest in a cool, dark spot 2-4 weeks; it rounds out as it cures.

Safety: patch-test a small skin area; wait 24h, stop at irritation. Keep from eyes and flames; store away from kids.
"""

MAX_CHARS = 1000
AIM_MIN = 850
AIM_MAX = 1000
REQUIRED_NOTES = [
    "sandalwood", "cardamom", "iris", "violet",
    "ambrox", "leather", "papyrus", "cedar",
]


def write_entry():
    os.makedirs("/output", exist_ok=True)
    path = "/output/entry.txt"
    with open(path, "w", encoding="utf-8") as f:
        f.write(ENTRY_TEXT)
    os.chmod(path, 0o644)
    return path


def check_constraints():
    length = len(ENTRY_TEXT)
    assert length <= MAX_CHARS, f"Entry too long: {length} chars"
    assert AIM_MIN <= length <= AIM_MAX, (
        f"Entry length {length} outside aim band {AIM_MIN}-{AIM_MAX}"
    )

    lower = ENTRY_TEXT.lower()
    missing = [n for n in REQUIRED_NOTES if n not in lower]
    assert not missing, f"Missing required notes: {missing}"

    ingredient_amounts = [
        float(x) for x in re.findall(r"-\s*(\d+\.\d+)\s*$", ENTRY_TEXT, re.MULTILINE)
    ]
    assert len(ingredient_amounts) >= 8, (
        f"Expected at least 8 ingredient amounts, found {len(ingredient_amounts)}"
    )
    total = sum(ingredient_amounts)
    assert abs(total - 100.0) < 1e-9, f"Ingredient grams sum to {total}, not 100.0"

    alcohol_amount = ingredient_amounts[-1]
    assert alcohol_amount == max(ingredient_amounts), "Alcohol should be the bulk ingredient"
    sandalwood_amount = ingredient_amounts[0]
    aroma_materials = ingredient_amounts[:-1]
    assert sandalwood_amount == max(aroma_materials), (
        "Sandalwood should be the largest aroma material (excluding alcohol bulk)"
    )

    assert "alcohol" in lower or "ethanol" in lower, "Missing perfumer's alcohol/ethanol bulk"
    for kw in ("patch", "24h", "irritation", "eyes", "flame"):
        assert kw in lower, f"Missing safety keyword: {kw}"

    return True


if __name__ == "__main__":
    check_constraints()
    out_path = write_entry()
    print(f"Wrote {len(ENTRY_TEXT)} chars to {out_path}")
