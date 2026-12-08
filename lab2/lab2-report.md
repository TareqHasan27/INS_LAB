## Lab 2: Attacking Classic Crypto Systems — Report

**Name:** Mehedi Hasan Tareq  
**ID:** 2021831027  
**Language / tools:** Python 3 (numpy for the substitution attack)

Source code: `caesar_break.py`, `substitution_break.py`. Ciphertexts: `cipher_caesar.txt`, `cipher1.txt`, `cipher2.txt`.

---

# Checkpoint 1: Caesar cipher

**Cipher:** `odroboewscdrolocdcwkbdmyxdbkmdzvkdpybwyeddrobo`

## 1.1 Why a Caesar cipher is weak

A Caesar cipher replaces every letter with the letter `k` positions further in the alphabet. The whole key is the single number `k`, and there are only 26 possible values (0 to 25). An attacker does not need any cleverness: try every key (exhaustive search / brute force) and look for the one that gives readable text.

## 1.2 Approach

1. **Decrypt with every key.** For each `k` in 0..25, shift every ciphertext letter back by `k`.
2. **Let the program decide which candidate is English.** I did not want to depend on me reading 26 lines, so I score each candidate with a chi-squared statistic against the English letter frequencies of Table 1 in the lab manual:

   `chi2 = sum over letters of (observed - expected)^2 / expected`

   where `expected = frequency(letter) * (number of letters)`. The smaller the value, the closer the candidate's letter distribution is to English.
3. **Pick the candidate with the smallest chi-squared value** and print it.

## 1.3 Result

| Item | Value |
|------|-------|
| Key (encryption shift) | **10** (decryption = shift back by 10) |
| Plaintext | `ethereumisthebestsmartcontractplatformoutthere` |
| Reading with spaces | "Ethereum is the best smart contract platform out there" |

The correct key stands out clearly: for the other 25 shifts the plaintext is gibberish (for example shift 1 gives `ncqnandvrbc...`), and their chi-squared values are far larger. A quick manual check agrees: ciphertext `o` must become `e` (shift 10), and shifting all letters by 10 gives readable words with no gaps in meaning.

```
Best candidate (lowest chi-squared)
  Key (shift used for encryption) : 10
  Plaintext                       : ethereumisthebestsmartcontractplatformoutthere
```

(Full 26-line table: run `python3 caesar_break.py | tee caesar_output.txt`.)

## 1.4 Weakness demonstrated

The key space is tiny (26). A computer checks all of it instantly, so a Caesar cipher provides essentially no security. Making the alphabet bigger or hiding the algorithm does not help, because security must come from a large key space (Kerckhoffs's principle).

---

# Checkpoint 2: Substitution cipher

Two ciphertexts were encrypted with a mono-alphabetic substitution cipher using different keys. Spaces, punctuation and line layout were not encrypted.

## 2.1 Why brute force does not work, but the cipher is still weak

There are 26! (about 4 x 10^26) possible keys, so trying all of them is impossible. However, a substitution cipher has a fatal property: **a given plaintext letter is always replaced by the same ciphertext letter.** So the cipher changes *which* symbol is used but not *how often* each letter occurs, nor which letters appear next to each other. The statistical structure of English leaks straight through. That is what the manual's frequency table (Table 1) is for.

## 2.2 Approach, step by step

### Step 1: Frequency analysis (the manual's hint)

1. Count how often each ciphertext letter occurs.
2. Sort the ciphertext letters by frequency and match them rank by rank with the English letters sorted by frequency (Table 1): most frequent cipher letter -> `e`, next -> `t`, then `a`, `o`, `n`, and so on.
3. Decrypt with this first guess.

This gives a *partly* correct key. The top few letters are usually right, but letters with similar frequencies (for example `t, a, o, n, h, i, s, r` are all between 5 % and 10 %) get mixed up, and on a short text the observed frequencies are noisy. So the output is still unreadable. That is expected and is the reason a second step is needed.

### Step 2: Improving the key automatically (hill climbing)

To improve a guess, the computer needs a number that says how English-like a decryption is. I used **quadgram statistics** (frequencies of 4-letter groups such as `tion`, `that`, `ther`):

* A reference corpus `english_sample.txt` (about 1.5 MB of public-domain English books) is read once; for every 4-letter group I store `log10(probability)`.
* The score of a candidate plaintext = sum of `log10(prob)` of all its 4-letter groups (unseen groups get a small penalty). A higher score means more English-like text.
* **Hill climbing:**
  1. Start from a key (first from the frequency-analysis key, then from random keys).
  2. For every pair of cipher letters, try swapping the plaintext letters assigned to them.
  3. If the score improves, keep the swap; otherwise undo it.
  4. Repeat until no swap improves the score (a local optimum).
  5. Restart from random keys 20 times and keep the best key, because one run can get stuck in a local optimum.

Why quadgrams rather than only single-letter frequencies? Single-letter frequency cannot tell `etaoin...` from any other permutation of the same letters with similar counts, whereas 4-letter groups tell whether letters can sit *next to each other* in English. That extra information is what separates the confusable letters.

### Step 3: Result and sanity check

The program prints the key and the decrypted text (punctuation and layout unchanged). I checked the outcome by reading it: both outputs are fluent English, and about 90 % of the words are found in the reference corpus. The remaining words are proper names and rare words. The best score was reached from many different starting keys, which is also strong evidence that the solution is the true optimum.

## 2.3 Results

### Cipher-1 (406 letters)

* Best score: **-1661.6**
* Recovered key (cipher letter -> plaintext letter; `?` = this cipher letter never appears in the text, so its mapping cannot be learned):

```
cipher: a b c d e f g h i j k l m n o p q r s t u v w x y z
plain : i ? t o h n d b e q r k g l m a c s v w f u y p ? ?
```

* Start of the decrypted text: "in a particular and, in each case, different way ..." (full text: run `python3 substitution_break.py cipher1.txt --out plain1.txt`).

### Cipher-2 (1547 letters)

* Best score: **-6531.8**
* Recovered key:

```
cipher: a b c d e f g h i j k l m n o p q r s t u v w x y z
plain : b x i c l ? y o ? d t h n g a v u k f w e r m ? p s
```

* Start of the decrypted text: "bilbo was very rich and very peculiar" (full text: run `python3 substitution_break.py cipher2.txt --out plain2.txt`).

## 2.4 Which input was easier to break? Explain.

**Cipher-2 was easier.** The evidence from my own runs:

| Measure | Cipher-1 | Cipher-2 |
|---------|----------|----------|
| Number of letters | 406 | 1547 |
| Distinct cipher letters that occur | 23 | 23 |
| Text correct using **frequency analysis only** | 18.0 % | 66.2 % |
| Distinct letters assigned correctly by frequency ranks alone | 4 of 23 | 10 of 23 |
| Random restarts (out of 20) that reached the best score | 12 | 19 |
| Score per letter (best score / letters) | about -4.1 | about -4.2 |

Reasons:

1. **Length is the main factor.** Frequency analysis is a statistical method. The relative frequencies of a long text converge to the typical English frequencies (law of large numbers), while a 400-letter text deviates a lot. For Cipher-2 the first ranks of the frequency table already matched English closely (cipher letters `u`, `k`, `o` correspond to `e`, `t`, `a`, exactly as the table predicts), so two thirds of the text was already correct after step 1. For Cipher-1 the order was disturbed: its three most frequent cipher letters really stand for `e`, `o`, `t`, but rank matching guessed `e`, `t`, `a`, so everything after the first letter was already shifted out of place and only 18 % of the text was correct.
2. **More repeated patterns give more evidence.** In Cipher-2 a few short words repeat many times: `omj` 18 times (= "and"), `klu` 15 times (= "the"), `toz` 11 times (= "was"), `hs` 10 times (= "of"). A human attacker could fix `a, n, d, t, h, e, w, s, o, f` from these words alone (pattern/crib analysis). Cipher-1 has fewer repetitions (`cei` and `du` 5 times, `pfg` 4 times), so there is less to anchor on.
3. **The search is more reliable.** With more text the score function has a sharper peak: 19 of 20 random restarts reached the same best key for Cipher-2, but only 12 of 20 for Cipher-1, where several runs got stuck in different local optima (scores such as -2357 to -2497). A shorter ciphertext is also more ambiguous in principle, since several different keys may look almost equally English.

Both ciphers are still broken in about one second on a normal computer, so the weakness is demonstrated either way; the difference is how much help the attacker needs. With longer ciphertext the attack needs less computation and less guessing.

## 2.5 Weakness demonstrated

A substitution cipher has a huge key space (26!), but key space size alone does not give security. The cipher preserves letter frequencies, word lengths, word patterns and letter combinations of the plaintext, so statistical analysis recovers the key without searching the key space. Modern ciphers are designed to destroy exactly this structure (confusion and diffusion).

---

# How to reproduce

```powershell
pip install numpy
python caesar_break.py | tee caesar_output.txt
python substitution_break.py cipher1.txt --out plain1.txt | tee cipher1_run.txt
python substitution_break.py cipher2.txt --out plain2.txt | tee cipher2_run.txt
```
