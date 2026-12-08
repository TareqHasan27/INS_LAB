# Lab 2: Attacking Classic Crypto Systems

## Files
| File | Purpose |
|------|---------|
| `caesar_break.py` | Checkpoint 1: brute-force + chi-squared Caesar breaker |
| `substitution_break.py` | Checkpoint 2: frequency analysis + hill-climbing substitution breaker |
| `cipher_caesar.txt`, `cipher1.txt`, `cipher2.txt` | The ciphertexts from the lab manual |
| `english_sample.txt` | Public-domain English text (Alice, Persuasion, Thursday, Moby Dick, ...) used to learn quadgram statistics |
| `lab2-report.md` | Report: approach and thought process |

## Run
```bash
pip install numpy                       # only needed for substitution_break.py

python3 caesar_break.py | tee caesar_output.txt
python3 substitution_break.py cipher1.txt --out plain1.txt | tee cipher1_run.txt
python3 substitution_break.py cipher2.txt --out plain2.txt | tee cipher2_run.txt
```
Each run takes about one second. Options: `--restarts N` (default 20), `--seed S`.
