#!/usr/bin/env python3
"""
Checkpoint 2: Break a mono-alphabetic substitution cipher.

Approach (the thought process)
------------------------------
1. A substitution cipher has 26! (~4 x 10^26) keys, so brute force is
   impossible. But the cipher does NOT hide letter frequencies: every plaintext
   letter is always replaced by the same ciphertext letter.

2. Step 1 - Frequency analysis.
   Count the letters of the ciphertext, rank them, and match the ranking with
   the English ranking from Table 1 of the lab manual (most frequent cipher
   letter -> 'e', next -> 't', ...). This gives a first, *partly* correct key.
   On a short text the ranking is only roughly right (letters with similar
   frequencies get swapped), so the result is still unreadable.

3. Step 2 - Improve the key automatically (hill climbing).
   We need a number that tells "how English-like is this text". We use
   quadgram (4-letter group) statistics learned from a reference English
   corpus (english_sample.txt): the score of a text is the sum of
   log10(probability) of all its 4-letter groups. Then:
       - start from a key (the frequency-analysis key, or a random key),
       - try swapping the plaintext letters of every pair of cipher letters,
       - keep a swap if it increases the score, repeat until no swap helps,
       - restart a few times from random keys and keep the best result.

4. Output the key and the decrypted text; punctuation, spaces and layout of the
   ciphertext are kept as they are.

Usage:
    python3 substitution_break.py cipher1.txt [--out plain1.txt] [--restarts 20]

Requires: python3 and numpy   (pip install numpy)
"""
import argparse
import math
import random
import string
import sys

import numpy as np

# Table 1 from the lab manual (percent)
ENGLISH_FREQ = {
    'a': 8.05, 'b': 1.67, 'c': 2.23, 'd': 5.10, 'e': 12.22, 'f': 2.14,
    'g': 2.30, 'h': 6.62, 'i': 6.28, 'j': 0.19, 'k': 0.95, 'l': 4.08,
    'm': 2.33, 'n': 6.95, 'o': 7.63, 'p': 1.66, 'q': 0.06, 'r': 5.29,
    's': 6.02, 't': 9.67, 'u': 2.92, 'v': 0.82, 'w': 2.60, 'x': 0.11,
    'y': 2.04, 'z': 0.06,
}
ALPHA = string.ascii_lowercase


# --------------------------------------------------------------------------
# Language model: quadgram log-probabilities from a reference English corpus
# --------------------------------------------------------------------------
def build_quadgram_table(corpus_path):
    text = open(corpus_path, encoding="utf-8", errors="ignore").read().lower()
    arr = np.array([ord(c) - 97 for c in text if 'a' <= c <= 'z'], dtype=np.int64)
    idx = arr[:-3] * 17576 + arr[1:-2] * 676 + arr[2:-1] * 26 + arr[3:]
    counts = np.bincount(idx, minlength=26 ** 4).astype(np.float64)
    total = counts.sum()
    floor = math.log10(0.01 / total)             # penalty for unseen quadgrams
    table = np.full(26 ** 4, floor)
    seen = counts > 0
    table[seen] = np.log10(counts[seen] / total)
    return table


def score(plain_idx, table):
    p = plain_idx
    idx = p[:-3] * 17576 + p[1:-2] * 676 + p[2:-1] * 26 + p[3:]
    return table[idx].sum()


# --------------------------------------------------------------------------
# Step 1: frequency analysis
# --------------------------------------------------------------------------
def frequency_key(cipher_idx):
    """Return key[c] = plain letter index, by matching frequency ranks."""
    counts = np.bincount(cipher_idx, minlength=26)
    cipher_rank = sorted(range(26), key=lambda c: (-counts[c], c))
    english_rank = sorted(ALPHA, key=lambda ch: -ENGLISH_FREQ[ch])
    key = np.zeros(26, dtype=np.int64)
    for c, e in zip(cipher_rank, english_rank):
        key[c] = ord(e) - 97
    return key, counts


def print_frequency_table(counts):
    n = counts.sum()
    print("Step 1 - Frequency analysis (%d letters)" % n)
    print("  %-7s %-7s %-9s | %-7s %-9s" % ("Rank", "Cipher", "Freq %", "English", "Freq %"))
    cipher_rank = sorted(range(26), key=lambda c: (-counts[c], c))
    english_rank = sorted(ALPHA, key=lambda ch: -ENGLISH_FREQ[ch])
    for r in range(26):
        c = cipher_rank[r]
        e = english_rank[r]
        print("  %-7d %-7s %-9.2f | %-7s %-9.2f" %
              (r + 1, chr(c + 97), 100.0 * counts[c] / n, e, ENGLISH_FREQ[e]))
    print()


# --------------------------------------------------------------------------
# Step 2: hill climbing
# --------------------------------------------------------------------------
def hill_climb(cipher_idx, key, table):
    key = key.copy()
    best = score(key[cipher_idx], table)
    improved = True
    while improved:
        improved = False
        for i in range(25):
            for j in range(i + 1, 26):
                key[i], key[j] = key[j], key[i]
                s = score(key[cipher_idx], table)
                if s > best + 1e-9:
                    best = s
                    improved = True
                else:
                    key[i], key[j] = key[j], key[i]      # undo the swap
    return key, best


def decrypt(text, key):
    out = []
    for ch in text:
        if 'a' <= ch <= 'z':
            out.append(chr(int(key[ord(ch) - 97]) + 97))
        elif 'A' <= ch <= 'Z':
            out.append(chr(int(key[ord(ch) - 65]) + 65).upper())
        else:
            out.append(ch)
    return "".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cipher_file")
    ap.add_argument("--corpus", default="english_sample.txt")
    ap.add_argument("--restarts", type=int, default=20)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out", help="write the decrypted text to this file")
    args = ap.parse_args()

    cipher_text = open(args.cipher_file).read().strip()
    cipher_idx = np.array([ord(c) - 97 for c in cipher_text.lower()
                           if 'a' <= c <= 'z'], dtype=np.int64)
    print("Cipher file : %s  (%d letters)\n" % (args.cipher_file, len(cipher_idx)))

    table = build_quadgram_table(args.corpus)

    # ---- Step 1
    f_key, counts = frequency_key(cipher_idx)
    print_frequency_table(counts)
    print("Decryption using ONLY the frequency-rank key (first 150 chars):")
    print("  " + decrypt(cipher_text, f_key)[:150].replace("\n", " "))
    print()

    # ---- Step 2
    print("Step 2 - Hill climbing with quadgram score (%d restarts)" % args.restarts)
    rng = random.Random(args.seed)
    best_key, best_score = hill_climb(cipher_idx, f_key, table)
    print("  start from frequency key   -> score %.1f" % best_score)
    for r in range(args.restarts):
        perm = list(range(26))
        rng.shuffle(perm)
        k, s = hill_climb(cipher_idx, np.array(perm, dtype=np.int64), table)
        flag = ""
        if s > best_score + 1e-9:
            best_key, best_score, flag = k, s, "  <- new best"
        print("  random restart %-2d          -> score %.1f%s" % (r + 1, s, flag))
    print()

    # ---- Result
    plain = decrypt(cipher_text, best_key)
    print("Recovered key (cipher -> plain):")
    print("  cipher: " + " ".join(ALPHA))
    print("  plain : " + " ".join(chr(int(best_key[c]) + 97) for c in range(26)))
    print()
    same = sum(counts[c] for c in range(26) if f_key[c] == best_key[c])
    print("Letters already correct with frequency analysis alone: %.1f%% of the text"
          % (100.0 * same / counts.sum()))
    print()
    print("Decrypted text:")
    print(plain)
    if args.out:
        open(args.out, "w").write(plain + "\n")
        print("\n(saved to %s)" % args.out)


if __name__ == "__main__":
    main()
