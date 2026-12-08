#!/usr/bin/env python3
"""
Checkpoint 1: Break a Caesar cipher.

Idea
----
A Caesar cipher has only 26 possible keys (shift 0..25), so we simply try
all of them (brute force) and pick the candidate that looks most like English.

"Looks like English" is measured with a chi-squared statistic that compares the
letter frequencies of each candidate with the English letter frequencies given
in the lab manual (Table 1, Tom Sawyer). The smaller the chi-squared value,
the closer the candidate is to English.

Usage:  python3 caesar_break.py [cipher_file]
"""
import sys
import string

# Table 1 from the lab manual (percent)
ENGLISH_FREQ = {
    'a': 8.05, 'b': 1.67, 'c': 2.23, 'd': 5.10, 'e': 12.22, 'f': 2.14,
    'g': 2.30, 'h': 6.62, 'i': 6.28, 'j': 0.19, 'k': 0.95, 'l': 4.08,
    'm': 2.33, 'n': 6.95, 'o': 7.63, 'p': 1.66, 'q': 0.06, 'r': 5.29,
    's': 6.02, 't': 9.67, 'u': 2.92, 'v': 0.82, 'w': 2.60, 'x': 0.11,
    'y': 2.04, 'z': 0.06,
}


def shift_text(text, k):
    """Shift every letter of `text` by k positions (k may be negative)."""
    out = []
    for ch in text:
        if ch.islower():
            out.append(chr((ord(ch) - 97 + k) % 26 + 97))
        elif ch.isupper():
            out.append(chr((ord(ch) - 65 + k) % 26 + 65))
        else:
            out.append(ch)
    return "".join(out)


def chi_squared(text):
    letters = [c for c in text.lower() if c in string.ascii_lowercase]
    n = len(letters)
    if n == 0:
        return float("inf")
    score = 0.0
    for c in string.ascii_lowercase:
        observed = letters.count(c)
        expected = ENGLISH_FREQ[c] / 100.0 * n
        score += (observed - expected) ** 2 / expected
    return score


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "cipher_caesar.txt"
    cipher = open(path).read().strip()
    print("Cipher :", cipher)
    print()
    print("%-10s %-12s %s" % ("Shift", "Chi-squared", "Candidate plaintext"))
    print("-" * 78)

    results = []
    for k in range(26):
        plain = shift_text(cipher, -k)          # decrypt = shift backwards
        results.append((chi_squared(plain), k, plain))
        print("%-10d %-12.1f %s" % (k, results[-1][0], plain))

    best = min(results)
    print()
    print("Best candidate (lowest chi-squared)")
    print("  Key (shift used for encryption) :", best[1])
    print("  Plaintext                       :", best[2])


if __name__ == "__main__":
    main()
