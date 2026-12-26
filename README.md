# Cryptography after the quantum transition

**Post-quantum cryptography | NIST FIPS 203, 204 and 205 | Research, experiments and practical learning**

What happens when the public-key mathematics that protects the Internet stops being hard enough? This independent educational repository explores that question with standards-based explanations, a critical literature review, reproducible experiments and hands-on challenges.

## Start here

- **[Read the illustrated research report (PDF)](docs/research-report.pdf)** — university-level study, including fundamentals, protocol diagrams, all 18 parameter sets, original reference results, engineering case studies and exercises.
- [Research report source](docs/report.md) — editable Markdown.
- [Literature and evidence register](docs/sources.md) — exact links, access limits and critical reading notes.
- [Practical lab](docs/lab.md) — follow along without writing a cryptographic implementation.
- [Migration playbook](docs/migration.md) — a practical threat model, inventory, decision and rollout checklist.
- [Reference results](results/reference/) — genuine measured timings, checks and environment metadata, not simulated results.

## What the standards actually do

| Standard | Algorithm | Purpose | Security categories |
|---|---|---|---|
| FIPS 203 | ML-KEM | Establish a shared secret | 1, 3, 5 |
| FIPS 204 | ML-DSA | Authenticate messages | 2, 3, 5 |
| FIPS 205 | SLH-DSA | Stateless hash-based signatures | 1, 3, 5 |

A KEM does not encrypt arbitrary application messages. Signatures provide authenticity, not secrecy. The standards use different hardness assumptions and address different security goals.

## Quick start

Requires Python 3.10+ and OpenSSL 3.5+ with the default provider and the named algorithms enabled. No Python dependencies for the labs. Check `openssl version` and `openssl list -kem-algorithms`; some OS installations have older OpenSSL. Set `OPENSSL` to an absolute executable path or use `--openssl` if needed. Run from the repository root:

```sh
python -m unittest discover -s tests -v
python src/learn.py
python src/benchmark.py --rounds 3 --algorithms ML-KEM-768 ML-DSA-65 SLH-DSA-SHA2-128f --out results/quick
python src/benchmark.py --rounds 10 --out results/local
python src/analyze.py results/local
```

On Windows use `py -3` in place of `python` if necessary. Each output directory must be new; choose a different name for each run. The full sweep includes slow hash-based signatures and may take a long time. For a minimal smoke test use one round of ML-KEM-768. Optional chart/PDF regeneration requires `python -m pip install -r requirements-report.txt` and `python src/build_report.py`; the included PDF uses the bundled reference run.

## Repository map

```text
README.md                     Entry point
UPLOAD.md                     Exact GitHub upload steps
CITATION.cff                  Citation metadata
docs/research-report.pdf      Readable research report
docs/report.md                Editable source
docs/sources.md               Source access and review
docs/lab.md                   Experiments and questions
docs/migration.md             Engineering playbook
data/parameters.csv           Standard raw byte lengths
src/benchmark.py              OpenSSL-based benchmark + checks
src/analyze.py                Summaries and portable text analysis
src/learn.py                  Toy math and network budget learning
src/build_report.py           Rebuild the PDF
tests/test_research.py        Unit tests
results/reference/            Raw and summary CSV, checks, environment
.github/workflows/checks.yml  Automated unit checks and PQ smoke test
```

## Evidence and limits

The reference run is a pilot with five timed trials per operation across nine algorithms (seven PQ variants and two classical signatures). It uses fresh temporary keys and verifies round trips, signature/message alterations, and ML-KEM implicit rejection. CLI times include process startup, file I/O and key parsing; they do not represent core algorithm time. No energy, memory, network or side-channel measurements were performed. The full 18-variant catalogue is standards-derived; not every variant is in the reference run. No claim of FIPS validation is made.

This is an educational portfolio project, not peer-reviewed research, a production protocol, or a submission to a university. The initial text and code were prepared with AI assistance; review and reproduce the work before claiming independent authorship or submitting it for credit. Third-party articles remain their respective owners' work. See the [evidence register](docs/sources.md).
