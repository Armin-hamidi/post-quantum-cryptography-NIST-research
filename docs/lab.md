# Guided labs

Run commands from the repository root. Read the PDF before running them. Use disposable keys only. Python 3.10+ and OpenSSL 3.5+ are required. No external servers, credentials, or personal data are needed.

## Lab 1 — The noisy equation

`python src/learn.py`

Find the best candidate in the toy modulus-17 problem. Change the noise vector and see whether the correct secret still wins. Explain why exhaustive search is feasible only because the example is tiny. Real ML-KEM is not implemented here.

## Lab 2 — Two parties, one secret

`python src/benchmark.py --rounds 1 --algorithms ML-KEM-768 --out results/lab2`

Read `checks.csv`: a genuine shared secret agrees at both ends; a same-length modified ciphertext yields a different 32-byte secret. Decapsulation success is not peer authentication. Explain why a protocol must confirm the key and authenticate the transcript.

## Lab 3 — A firmware signature

`python src/benchmark.py --rounds 3 --algorithms ED25519 ML-DSA-44 SLH-DSA-SHA2-128f --out results/lab3`

The lab signs a fixed message; verification must succeed before a bit is flipped in either the message or the signature. Compare output bytes. How would a device obtain a trusted public key? How would you prevent replay of a legitimately signed old release?

## Lab 4 — A bandwidth challenge

`python src/learn.py --payload 1200`

Assume 1,200 bytes of abstract payload per chunk. For ML-KEM-768, key + ciphertext is 2,272 bytes, two chunks. For ML-DSA-65, public key + signature is 5,261 bytes, five chunks. This is not a prediction of TCP segments, QUIC datagrams or actual TLS wire size. Change the payload to 256 and explain the consequences for a constrained link.

## Lab 5 — Reproducibility

`python src/benchmark.py --rounds 30 --algorithms ML-KEM-768 ML-DSA-65 --out results/lab5`

`python src/analyze.py results/lab5`

Record CPU, OS, OpenSSL and background load. Repeat with a different output directory and compare medians and p95. Why can process startup dominate? How could a persistent native EVP harness improve the experiment? Do not compare your values directly to a Raspberry Pi study unless methods match.

## Lab 6 — Slow versus fast

`python src/benchmark.py --rounds 2 --algorithms SLH-DSA-SHA2-128s SLH-DSA-SHA2-128f --out results/lab6`

The small-signature variant may take much longer. Compare signature length, signing and verification. Use separate output folders for SHAKE variants. If your CPU is slow, use one round.

## Solutions and discussion

1. The toy residual score is 3 for secret 7. Increasing dimensions and changing distributions makes the real search very different; toy success is not a break.
2. Anyone can encapsulate to a public key; the KEM itself does not identify a sender. An altered ciphertext may cause implicit rejection rather than an error.
3. A trust anchor, certificate or securely provisioned key is needed. Signed versions, freshness policies and rollback protection address replay.
4. Chunk count is ceiling(total / payload). It omits headers, certificates, retransmission and fragmentation.
5. The p95 estimate from five samples is just the maximum; it is not a stable tail estimate. Use longer runs, warm-up, randomized order, a fixed software build and repeated independent batches.
6. Both variants use the same security category; different parameter choices change speed and size. Neither is universally superior.
