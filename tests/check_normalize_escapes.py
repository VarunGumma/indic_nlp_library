"""Regression check for double-escaped Unicode escapes in indicnlp/normalize/indic_normalize.py.

Run from the repository root:  python tests/check_normalize_escapes.py
Exits 0 if all checks pass.
"""
import os
import sys

_here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(_here) if os.path.basename(_here) == "tests" else _here)
from indicnlp.normalize.indic_normalize import IndicNormalizerFactory  # noqa: E402

f = IndicNormalizerFactory()
failures = []


def check(lang, text, expected):
    got = f.get_normalizer(lang).normalize(text)
    if got != expected:
        failures.append(f"{lang}: {text!r} -> {got!r}, expected {expected!r}")


# 1. A colon after digits / Latin letters must be left alone (0.1.1 turned "Ref:" into "Re\1ः").
for lang in ["hi", "mr", "pa", "gu", "or", "bn", "ta", "te", "kn", "ml"]:
    check(lang, "Ref: 12 SECTION A: 2:", "Ref: 12 SECTION A: 2:")

# 2. A colon after a letter of the script becomes that script's visarga (original library behaviour).
check("hi", "नाम:", "नामः")
check("pa", "ਨਾਮ:", "ਨਾਮਃ")
check("gu", "નામ:", "નામઃ")
check("or", "ନାମ:", "ନାମଃ")
check("bn", "নাম:", "নামঃ")
check("te", "పేరు:", "పేరుః")
check("kn", "ಹೆಸರು:", "ಹೆಸರುಃ")
check("ml", "പേര്:", "പേര്ഃ")

# 3. Precomposed nukta letters decompose to consonant + NUKTA (0.1.1 inserted the literal text "\u093C").
check("hi", "\u095b\u092e\u0940\u0928", "\u091c\u093c\u092e\u0940\u0928")   # ज़मीन
check("hi", "\u0958\u093e\u0928\u0942\u0928", "\u0915\u093c\u093e\u0928\u0942\u0928")  # क़ानून
check("pa", "\u0a36\u0a39\u0a3f\u0a30", "\u0a38\u0a3c\u0a39\u0a3f\u0a30")   # ਸ਼ਹਿਰ
check("bn", "\u09dc\u09be\u0995", "\u09a1\u09bc\u09be\u0995")               # ড়াক

# 4. No normalizer output may contain a literal backslash escape.
samples = {"hi": "\u0958\u0959\u095a\u095b\u095c\u095d\u095e\u095f", "pa": "\u0a33\u0a36\u0a59\u0a5a\u0a5b\u0a5e",
           "bn": "\u09dc\u09dd\u09df", "or": "\u0b5c\u0b5d"}
for lang, text in samples.items():
    got = f.get_normalizer(lang).normalize(text)
    if "\\" in got:
        failures.append(f"{lang}: {text!r} -> {got!r} contains a backslash")

if failures:
    print("FAILED:\n  " + "\n  ".join(failures))
    sys.exit(1)
print("All normalizer escape checks passed.")
