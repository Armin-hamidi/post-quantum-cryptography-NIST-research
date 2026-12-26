# Cryptography after the quantum transition

## Executive summary and research questions

Imagine a student sending a confidential research proposal to a university server in 2026. A passive observer cannot read the protected exchange, but can save the encrypted traffic. If its public-key establishment becomes breakable while the information is still sensitive, today's protection may fail tomorrow. A second problem is less obvious: an attacker able to forge signatures could impersonate a software publisher. Post-quantum cryptography (PQC) addresses these two different problems using algorithms that execute on ordinary computers.

This report studies the three foundational NIST standards finalized on 13 August 2024: ML-KEM, ML-DSA and SLH-DSA [1–3]. It combines a focused literature review, exact parameter sizes, an executable experiment, and engineering case studies. The key contribution is an educational bridge between mathematical concepts and decisions that affect a real system. The original measurements are a small OpenSSL command-line pilot, not a peer-reviewed performance claim.

**Research questions.** RQ1: How do key encapsulation and digital signatures differ, and what mathematical assumptions underlie the standardized families? RQ2: What are the size and practical speed trade-offs between parameter sets? RQ3: What does a reproducible experiment reveal, and where does its methodology stop supporting conclusions? RQ4: How should a security engineer translate the standards into a migration strategy?

**Main result.** The reference run verifies shared-secret agreement, detects altered messages and signatures, and illustrates implicit rejection for ML-KEM. All nine tested algorithm configurations passed the checks. Size comparisons cover all 18 original standardized variants. The measured timings demonstrate process-level costs and variability; they are not evidence of intrinsic cryptographic speed rankings.

**Reading route.** Beginners should read Chapters 1–7 first, then attempt the labs. Students can reproduce Chapters 8–11 and extend the method. Engineers can start with the threat model, wire-budget analysis and migration case studies. References distinguish official standards, reviewed research and inaccessible material.

---
# 01 | Why the quantum threat matters

## The lock and the signature

Public-key cryptography lets people communicate without having previously shared a secret. In a typical secure connection, public-key methods authenticate one or both peers and establish key material; efficient symmetric authenticated encryption protects the actual messages. In software distribution, signatures serve a different role: the verifier uses a trusted public key to establish whether a message was signed by the corresponding private key and has not been changed.

RSA depends on number-theoretic problems related to factoring; elliptic-curve systems depend on discrete logarithms. Shor's algorithm changes the asymptotic complexity of these problems on a sufficiently capable fault-tolerant quantum computer. This is a conditional future threat, not evidence that present-day quantum machines can routinely break deployed RSA or ECC. Grover's search gives a quadratic query advantage against idealized unstructured search. That matters for symmetric keys and hash security, but does not mean AES or all hashes suddenly become useless. Real resources, error correction and attack models matter.

## Harvest now, decrypt later

A useful planning inequality is D + M > Q, where D is the required confidentiality lifetime, M is migration lead time, and Q is an uncertain time until a relevant quantum attack becomes practical. It is not a forecast. For example, a fictional research archive with a 10-year confidentiality horizon and a 3-year transition requires planning even if the threat date is uncertain. Signatures have additional long-lived trust and upgrade risks.

@diagram timeline

**Think about it:** Which of your data would still matter to an attacker after ten years? A temporary access token and a genomic database have very different lifetimes. Start migration with the assets whose exposure cannot be undone.

---
# 02 | What NIST standardized

## Three different jobs and two foundations

NIST FIPS 203 defines ML-KEM, descended from CRYSTALS-Kyber. FIPS 204 defines ML-DSA, descended from CRYSTALS-Dilithium. FIPS 205 defines SLH-DSA, based on SPHINCS+. All three standards were published on the same day [1–3]. The standardized names matter: an older submission and its final standardized version should not be assumed wire-compatible.

@table standards

The NIST security categories are comparison targets, not a simple table of identical classical and quantum bit strengths. Categories 1, 3 and 5 use the difficulty of exhaustive key search against AES-128, AES-192 and AES-256 as reference targets; categories 2 and 4 use collision-finding targets for SHA-256 and SHA-384. A category expresses a broad resource-cost comparison for an attack, with important qualifications about cost models. ML-DSA-44 belongs to category 2, not category 1. RSA-3072 does not become an AES-192 equivalent merely because it appears next to a category-3 algorithm in a paper.

## Standards are not software certification

An algorithm specification defines operations, encodings and requirements. A library may implement these operations without being a validated cryptographic module. A system can use a standardized algorithm but still fail because it accepts an untrusted key, leaks secrets, uses randomness incorrectly, or permits downgrade. Check the current standard, errata, implementation and protocol policy separately. This project focuses on the original three FIPS publications rather than claiming to catalogue every later NIST PQC activity.

---
# 03 | Mathematical intuition: lattices and noise

## A problem that becomes harder when you add a little uncertainty

A lattice is a regular arrangement of points generated by integer combinations of basis vectors. Finding particular short vectors or recovering a hidden value from noisy algebraic relations can become difficult in high dimension. The word "module" refers to structured algebraic objects that sit between general vector settings and more structured ring settings. The structure helps implementations operate efficiently, but it must be accounted for in security analysis.

Learning with Errors (LWE) can be introduced with a tiny equation: b = a*s + e mod q. Here a is public, s is a hidden value, e is a small error, and q is a modulus. Without error, invertible coefficients can reveal the secret. With error, exact equations no longer line up. In a deliberately insecure toy example, q = 17, s = 7, a = (3, 5, 8, 11) and e = (1, -1, 0, 1). The corresponding b values are (5, 0, 5, 10). Try candidates 0 through 16 and score their centered modular residuals. The correct secret gets a squared-error score of 3.

@diagram lattice

ML-KEM uses a structured polynomial setting with degree 256 and modulus 3329. Products, modular reduction, encoding and sampling are important components. The number-theoretic transform (NTT) accelerates polynomial arithmetic by transforming suitable operations into simpler ones. It is not the security assumption itself. ML-DSA uses a related but distinct module-lattice setting, with different arithmetic parameters and assumptions. Its security must not be inferred simply from sharing the word lattice.

**Lab:** Run `python src/learn.py`. Change the toy noise and explain why enumeration of 17 candidates tells us nothing about the feasibility of attacking real parameter sets. This example is mathematics only, never a secure cryptosystem.

---
# 04 | ML-KEM: agreement without sending the secret

## The three-operation interface

A receiver generates an encapsulation key and a decapsulation key. The sender obtains the public encapsulation key and executes encapsulation, which creates a ciphertext and a shared secret. The receiver decapsulates the ciphertext with its private key to obtain the matching secret. There is no need to send that secret directly. A higher-level protocol derives suitable traffic keys from the shared value and uses authenticated symmetric encryption.

@diagram kem

ML-KEM uses a public-key encryption component internally, together with additional transformations that support chosen-ciphertext security. This internal component is not a general application encryption API. A correct encapsulation and decapsulation agree; altered same-length ciphertexts are handled using implicit rejection, where decapsulation derives a fallback secret rather than simply revealing whether the ciphertext was valid. A successful decapsulation call therefore does not prove a sender is authentic. The lab tests that modifying a ciphertext changes the resulting shared secret, not that the API necessarily returns an error.

@table kem

The shared secret is 32 bytes for all three parameter sets [1]. ML-KEM-768 requires 1,184 public-key bytes and 1,088 ciphertext bytes, a total of 2,272 raw bytes if both cross a link once. ML-KEM-1024 increases that combined budget to 3,136 bytes. Private-key byte sizes refer to standardized expanded encodings, not a PEM file or seed-only storage format.

**Design question:** If a sender receives a public key from an unauthenticated channel, who could substitute their own? The KEM alone has no answer. Authentication and transcript binding must come from an appropriate protocol.

---
# 05 | ML-DSA: signing the message, not hiding it

## From commitment to verification

A signature scheme consists of key generation, signing and verification. The signer uses a private key to generate an authenticator for a message; anyone with the correct trusted public key can check it. Verification does not reveal the private key and it does not prevent reading the original message.

ML-DSA builds on structured lattice relations. At a conceptual level, signing samples a short masking vector, constructs a commitment, hashes message-dependent material into a challenge, and forms a response involving the secret. Rejection sampling and bounds help keep the published response from exposing useful secret-dependent information. Verification reconstructs the relevant commitment information, checks bounds and checks the challenge. This is an intuition rather than an implementation specification: the precise encoding, rounding, hints and context handling are normative details of FIPS 204.

@diagram signature

@table mldsa

The smallest set uses a 2,420-byte signature; ML-DSA-65 uses 3,309 bytes; ML-DSA-87 uses 4,627 bytes [2]. The same fixed message can produce different valid signatures in randomized operation. Comparing byte-for-byte signatures from different runs is therefore not a useful correctness test. Verification with the appropriate public key is the test.

**Engineering lesson:** Authenticity depends on key trust. A valid signature under a key supplied by an attacker is not proof of the identity you intended to authenticate. Protect trust anchors and key distribution, and keep protocol-specific domain separation and context consistent.

---
# 06 | SLH-DSA: a different mathematical foundation

## Hash chains and trees

A hash-based signature can be understood using a one-way hash chain. Revealing a suitable point on a chain allows a verifier to hash forward and compare with a known endpoint. A full signature scheme needs far more than that simple picture: secure encoding, many chains, and a way to authenticate numerous one-time signing keys without publishing every one of them.

Merkle trees compress trust in many leaves into a single root. An authentication path contains the siblings needed to recompute the root from one leaf. SLH-DSA combines a forest of few-time signatures (FORS), Winternitz one-time signatures (WOTS+) and a hypertree of authenticated subtrees. It avoids the signer-side state management required by stateful hash-based approaches. Stateless does not mean careless key reuse: observe the standard's usage constraints, secure randomness and key custody requirements.

@diagram tree

The two hash-function families are SHA2 and SHAKE. Each supports three category choices and two styles: `s` favors smaller signatures, and `f` favors faster signing. The public keys are especially small, but the signatures can be much larger than lattice signatures. This is a trade-off, not a defect; it may be attractive where diversification of security assumptions is important and the large signatures are acceptable.

**Case:** A firmware image is signed once and verified by thousands of devices. The signing machine may tolerate a slower operation, but each device must store and parse the larger signature. The design decision depends on both sides of that relationship, not on signing speed alone.

---
# 07 | A complete parameter-set atlas

## All twelve SLH-DSA sets

The table lists the raw encodings defined in FIPS 205 [3]. SHA2 and SHAKE variants with the same numeric and suffix label have matching sizes; that does not establish matching execution times. The private key occupies 4n bytes, the public key 2n bytes, and the signature length depends on the chosen tree and forest parameters. See Section 11 of the standard for the underlying parameters.

@table slh

@chart sizes

The two signature families should be compared by role, threat model and category, not by comparing a signature to a KEM ciphertext as though both were interchangeable. For example, at category 3, ML-DSA-65 uses 3,309 signature bytes while SLH-DSA-SHA2-192s uses 16,224: roughly 4.9 times as many signature bytes. Conversely, the raw public key of the latter is just 48 bytes versus 1,952. A cached public key changes the practical comparison because it is not retransmitted for every signature.

These are exact standard-defined lengths; the figure is not a benchmark. Certificates, container encodings, protocol headers, message framing and seed-based key storage alter actual transmitted or stored sizes.

---
# 08 | Literature review: what evidence is available?

## Method and source boundaries

The review is a focused narrative synthesis of the seven requested sources, not a systematic literature review. The NIST documents provide the normative basis. Research articles inform the motivation, evaluation questions and deployment discussion. This report does not aggregate incompatible numerical results across papers. The complete access register is in `docs/sources.md`.

@table sources

The ARMv8 study by Cemile İnce [4] uses a cooled Raspberry Pi 4 and contrasts classical algorithms in OpenSSL with lattice-based methods in liboqs. It examines latency, energy, memory and communication cost. Its discussion reports favorable computational scaling for the lattice algorithms in the chosen environment. However, the experimental mapping deserves scrutiny: Table 1 groups ML-DSA-44 with category 1 and aligns RSA sizes with higher categories without establishing equivalent classical strengths. Library differences also complicate direct attribution of performance to mathematical families.

Sakwa and Li [6] review implementations across processors and specialized hardware, deployment costs, side-channel concerns and migration in network protocols. Only the public preview and abstract were verified, so specific benchmark values and methodological details are not quoted. Liu and Moody [7] discuss the Internet transition and possible future uses of quantum technologies for secret-key protection and trustworthy quantum computation. Their April 2024 paper predates the final FIPS publications and is not an evaluation of those final standards.

One requested ScienceDirect record [5] could not be retrieved or independently identified. No conclusion is attributed to it. This is a material limitation. A reader with institutional access can complete the evidence register and revise the synthesis after reading the methods and conclusions. The three standard PDFs also could not be directly retrieved; official pages and indexed tables were available.

---
# 09 | Experiment design and reproducibility

## Research hypotheses and controls

H1: Standard raw ciphertext and signature lengths match outputs from the OpenSSL implementation. H2: Valid operations round-trip correctly, while selected modifications change a KEM shared secret or invalidate a signature. H3: CLI wall-clock measurements reveal observable end-to-end operational differences, but fast primitives may be indistinguishable from command overhead in this design.

@diagram workflow

The reference run uses OpenSSL 3.5.5, Python 3.13.5, Linux x86-64 on an AMD EPYC 9V74 host environment. Five measured trials per algorithm follow one warm-up with negative checks. Every trial generates a fresh key; the message is fixed at 47 bytes. Commands run sequentially with a monotonic high-resolution timer. Public-key extraction and Python-side checks occur outside timed operations. Each measurement includes subprocess creation, OpenSSL initialization, key loading and file writing as applicable. Output data are raw ciphertext/signature lengths, not PEM key lengths.

The nine reference configurations are three ML-KEM, three ML-DSA, SLH-DSA-SHA2-128f, Ed25519 and RSA-3072/PSS with SHA-256. Classical signatures are context baselines, not matched PQ security categories. The code supports all 18 original PQ parameter sets. The first attempted full sweep exceeded the available execution budget and was excluded; the smaller completed run is the only published dataset.

Median summarizes central tendency; p95 is calculated by nearest rank. With five samples the p95 equals the maximum, so it is only descriptive. There is no claim of statistical significance or stable tail latency. The raw samples and exact environment metadata remain in `results/reference/`.

---
# 10 | Results: key establishment

## Three ML-KEM parameter sets

@table kemresults

@chart kemtime

Each row represents five measured CLI executions of the named operation. The values above are measured milliseconds, not estimates of native cryptographic computation. A new process is created for each operation, and each trial generates a new key. In particular, a larger standardized parameter set may appear faster in a small wall-clock sample because startup, scheduling and I/O vary. The observed median pattern therefore does not support a monotonic performance conclusion.

All three configurations produced matching 32-byte shared secrets on the valid path. The sampled altered ciphertexts produced a different 32-byte secret on the negative path. The output lengths matched FIPS 203. These results support H1 and H2 for these tested cases only. They are not a known-answer test suite, a proof of cryptographic security, or a demonstration of resistance to timing attacks.

The exact raw-size trade-off is much more stable than the time comparison: the public-key-plus-ciphertext totals are 1,568, 2,272 and 3,136 bytes respectively. An engineer needs both categories of evidence, but must understand that a protocol handshake adds more data than these values.

---
# 11 | Results: signatures and the cost of trust

@table sigresults

@chart sigtime

All six reference signature configurations successfully verified their original message and rejected the chosen modified message and modified signature during warm-up. Their signature lengths matched the catalogue. RSA-3072 is measured with PSS, not PKCS#1 v1.5; its key generation is variable because prime search is probabilistic. Ed25519 is a classical comparison, not a quantum-resistant recommendation.

The measured SLH-DSA-SHA2-128f signing median is higher than the measured ML-DSA signing medians in this pilot. RSA key generation is the largest median among the tested key-generation commands. These statements describe the bundled run only. The sample is small, the machine is shared, the timing includes I/O, and the reference run contains only one SLH-DSA variant. To make a robust signing comparison, repeat using native library calls, fixed message-size groups, multiple independent batches and more samples.

**Security conclusion:** A functional test demonstrates behavior under a chosen input. It cannot prove that signatures are unforgeable, that a library is constant-time, or that a secure boot process correctly establishes trust.

---
# 12 | Beyond milliseconds: bandwidth and resource budgets

## Worked example: an imaginary constrained link

Suppose a link can carry 1,200 bytes of abstract payload per chunk. Ignore framing, certificates, retransmission, encryption overhead and transport segmentation. If a data object contains B bytes, the minimum number of hypothetical chunks is ceiling(B / 1200). This is a teaching model only, not a network capture or measured packet count.

@table budget

At 1 Mbit/s, the ideal serialization delay of 17,088 bytes is 136.704 ms (bytes × 8 / 1,000,000 seconds). A 2,420-byte signature takes 19.36 ms under the same assumptions. A real network adds headers, contention, retransmission, congestion control and receiver processing. On a constrained device, additional copying and allocation can matter as much as the cryptographic computation itself. A cached public key need not be transmitted every time; conversely a certificate chain can require multiple signatures.

## What the pilot does not measure

Memory usage requires an explicit definition: peak process RSS includes library and runtime costs, while stack use or heap allocations answer narrower questions. Energy measurement needs a power model or instrumentation. For example, total joules can be estimated by integrating watts over time; baseline subtraction must be explained. Measuring elapsed time is not the same as measuring energy. The ARMv8 literature [4] motivates these dimensions, but our desktop/container experiment does not replicate them.

**Exercise:** Use `src/learn.py --payload 256`, then calculate the ideal serialization delay at 250 kbit/s. Design a realistic test with captured protocol bytes rather than hypothetical chunks.

---
# 13 | Case study: university HTTPS and long-lived records

## Architecture and assets

Consider a fictional university with public APIs, research datasets, student records, VPN access and embedded laboratory devices. It has a mixed ecosystem of browsers, reverse proxies, internal TLS libraries and old firmware. The threat model includes passive collection now, later decryption, active impersonation, and replay or downgrade during transition. A compromised endpoint remains outside what a new public-key primitive alone can fix.

A standards-based migration can use a protocol-defined hybrid key establishment combining a classical method and a PQ KEM, where supported. The security argument depends on how the protocol binds its component secrets, negotiation and transcript. Do not invent a combiner by concatenating secrets, and do not assume that hybrid key establishment automatically makes certificate signatures quantum-resistant. These are separate migration tracks.

@diagram migration

Start with inventory: which applications establish keys, which sign, which verify, which store encrypted data, which rely on third-party key-management systems? Next prioritize records with long confidentiality lifetimes and update mechanisms that will be hard to replace. Then identify versions, negotiated algorithm policies and client capabilities. Test a representative set of clients for handshake success, latency, wire bytes, certificate chain handling and downgrade behavior. Roll out incrementally with monitoring and a documented recovery plan.

**Decision memo:** A pilot that improves confidentiality without breaking client access can be valuable, but the team must also plan replacement of vulnerable authentication dependencies. The endpoint and its trust store are still part of the security boundary. The accompanying migration playbook offers a concrete inventory and acceptance checklist.

---
# 14 | Case study: secure firmware and cryptographic agility

## A signed update is a promise with conditions

Imagine a sensor deployed for fifteen years in an industrial research facility. Its manufacturer signs firmware; the sensor verifies each update before activation. The trust anchor may be burned into boot ROM or provisioned at manufacturing time. A future transition to a PQ signature algorithm is difficult if the old boot stage cannot parse the new key type or signature length. This is why cryptographic agility is a system property, not merely a list of supported algorithms.

A candidate design uses a signed manifest containing the firmware digest, version, device model and policy constraints. Verification must use the authorized trust anchor and reject old versions when rollback would violate policy. Key rotation and recovery require careful authorization. A correctly signed malicious or vulnerable image is still dangerous; release governance and build security are separate requirements. A signature is an authentication tool, not proof that software is safe.

@table decision

The appropriate algorithm depends on hardware budget, signing frequency, update bandwidth, verification implementation and assumptions. ML-DSA and SLH-DSA are plausible study candidates for different situations, not universal choices. A larger signature could be acceptable when a multi-megabyte firmware image is updated infrequently, while the same signature would dominate a tiny telemetry message. Measure the actual end-to-end update path.

**Review questions:** What happens if a signer is compromised? Can the device revoke the trust anchor? Does a recovery key bypass normal anti-rollback controls? Can an attacker force a legacy verification mode? Document these scenarios before deployment.

---
# 15 | Practical lab notebook and answer key

## Exercise A — Noisy equations

Run `python src/learn.py`. Why does the residual score recover secret 7? Answer: the tiny candidate space allows enumeration, and the correct candidate fits the chosen small errors best. Real module-lattice instances use very different dimensions, distributions and search complexity. A toy is not a cryptanalysis result.

## Exercise B — Shared-secret agreement

Run `python src/benchmark.py --rounds 1 --algorithms ML-KEM-768 --out results/lab2`. Inspect the checks and raw CSV. Why does tampering not always cause an error? Answer: ML-KEM's implicit rejection produces a fallback secret for an invalid same-length ciphertext. A protocol should authenticate peers and confirm appropriate key use; the raw KEM is not an authenticated channel.

## Exercise C — The fake firmware release

Run `python src/benchmark.py --rounds 3 --algorithms ED25519 ML-DSA-44 SLH-DSA-SHA2-128f --out results/lab3`. Which signatures are larger? Which is PQ-resistant under current assumptions? Answer: the two standardized PQ signatures are larger in this comparison. Ed25519 is classical and vulnerable to a sufficiently capable quantum attack. Size alone does not determine security or suitability.

## Exercise D — Reproduce, challenge, improve

Run `python src/analyze.py results/reference`. Then repeat the experiment using a different output directory and 30 rounds. Record software versions and machine conditions. Explain why the two runs differ. Answer: process startup, scheduling, key generation, cache state, CPU frequency and randomness may all change observed results. To isolate primitive execution, create a persistent native EVP harness and control the experimental conditions.

## Exercise E — Think like a reviewer

Find three reasons not to reproduce the ARM paper's ranking as a universal statement. Answer: platform differences, different implementations, and mismatched security/functionality comparisons. Add exact algorithm versions, and separate signature, KEM and key-agreement operations in your own analysis.

---
# 16 | Limitations, future research and conclusion

## Internal and external validity

The pilot is deliberately narrow: one reference environment, five samples per operation, one warm-up, one fixed message and nine configurations. It is sequential rather than randomized. Shared host scheduling and subprocess startup can dominate fast operations. There is no isolated hardware measurement, no memory profiling, no power instrumentation, no network trace, no side-channel evaluation and no formal verification. Tests check functional behavior, not certification or proof of security. The full 18-variant benchmark is provided, but the archived complete run tests only seven of those variants plus two classical signatures. Source [5] is inaccessible, source [6] is preview-only, and the NIST PDFs were accessible through indexed excerpts rather than full direct retrieval. This is an educational draft prepared with AI assistance, not original independent peer-reviewed work.

## A stronger follow-up experiment

Use a fixed native EVP build with hardware and compiler metadata. Benchmark each operation in an already initialized process with many independent batches, randomly interleave algorithms, and record message lengths. Control CPU frequency and affinity when appropriate, and disclose whether accelerated instructions are enabled. Publish raw observations and confidence intervals, retain failed trials, and distinguish setup costs from repeated operation costs. Add actual power, memory and packet measurements on Raspberry Pi and x86 under matched methods. Consider interoperability and known-answer tests from an appropriate validation suite separately from performance tests.

## Conclusion

The transition to PQC is both a cryptographic and a systems-engineering problem. ML-KEM establishes secret material; ML-DSA offers module-lattice-based signatures; SLH-DSA provides a hash-based alternative with different communication and computational trade-offs. No single primitive solves every security goal. The strongest conclusion from this project is not that one algorithm wins a race, but that reliable security choices require a clear threat model, correct functionality, standardized parameters, reproducible evidence, trustworthy integration and a plan for change.

---
# 17 | Security definitions: what do the proofs mean?

## Confidentiality under an active attacker

In a KEM indistinguishability game, a challenger creates a keypair and gives an adversary the public key. The adversary receives a challenge ciphertext along with either the corresponding real shared secret or an independent random value. Its goal is to distinguish the two. A chosen-ciphertext (CCA) model allows decapsulation queries, except for the protected challenge ciphertext, under the rules of the game. A secure design makes the adversary's distinguishing advantage negligible in the appropriate model. In practice the mathematical claim depends on assumptions, parameter choices and implementation behavior.

## Authentication under chosen messages

For signatures, existential unforgeability under chosen message attack (EUF-CMA) models a party that can obtain signatures on messages of its choice. Its goal is a valid signature on a fresh message that it has not previously requested. This is stronger than merely verifying that a modified file fails. It does not imply that the signer is authorized to approve every message, that keys are protected against physical compromise, or that a protocol prevents replay.

## Three different security boundaries

First comes the mathematical construction and its parameters. Second comes the implementation: its randomness, error handling, memory safety and behavior under timing, power or fault observation. Third comes the protocol and operational system: key identity, negotiation, context, certificate validation, authorization, logging and recovery. Each layer has distinct failure modes. A standardized primitive can be deployed incorrectly at any layer.

**Research prompt:** Design a test matrix for these boundaries. A functional round trip belongs in the second layer, a cryptanalysis paper addresses the first, and a downgrade-resistance test belongs in the third. Which claims can a unit test support? Which require a formal proof, an independent security evaluation or a protocol-specific interoperability test?

---
# 18 | A manual experiment with OpenSSL

## Understand what the benchmark automates

In an empty disposable directory, check `openssl version`. This exercise requires OpenSSL 3.5 or later with ML-KEM enabled. Do not reuse any actual private key; the files below are local lab artifacts. The automated Python harness creates and removes its own temporary directory instead.

`openssl genpkey -algorithm ML-KEM-768 -out key.pem`

`openssl pkey -in key.pem -pubout -out pub.pem`

`openssl pkeyutl -encap -pubin -inkey pub.pem -out ct.bin -secret a.bin`

`openssl pkeyutl -decap -inkey key.pem -in ct.bin -secret b.bin`

The first command generates a keypair, the second exports the public portion, and the final two commands establish the shared secret through encapsulation and decapsulation. The files `a.bin` and `b.bin` should each be 32 bytes and contain the same bytes. Compare them locally using Python, without printing their contents:

`python -c "from pathlib import Path; import hmac; print(hmac.compare_digest(Path('a.bin').read_bytes(), Path('b.bin').read_bytes()))"`

The result should be True. The ciphertext has 1,088 bytes. The PEM files are encoded containers, and their on-disk lengths will not necessarily equal the expanded raw key lengths in the standard. Delete the lab files after the exercise; deleting a file is not a guarantee of secure erasure on every storage medium.

## Reading the data files

The benchmark records one row per operation per trial. `raw.csv` contains the elapsed time and the associated ciphertext or signature length. `summary.csv` groups the same rows by algorithm and operation. `checks.csv` records the successful warm-up checks. `metadata.json` records the environment and complete-run status. Run `python src/analyze.py results/reference` to independently recalculate summaries from raw samples and verify the row count and output lengths. A run interrupted before completion must not be interpreted as a complete dataset.

---
# 19 | Glossary and a learning roadmap

@table glossary

## A four-stage learning path

Start with modular arithmetic, hashes, symmetric authenticated encryption and public-key roles. Then read FIPS 203 and reproduce a KEM exchange. Next study signature verification, trust anchors, and the parameter tables of FIPS 204 and FIPS 205. Finally revisit the benchmark and migration scenarios with a researcher's skepticism: separate measurements from hypotheses, and security claims from observed functionality.

A strong portfolio extension is to replace the CLI timing method with a native harness, document its differences, and publish the new samples alongside rather than overwriting the archived run. A strong academic extension is to obtain the missing literature, define inclusion criteria, and compare studies by platform, operation, parameter set, library, and experimental controls. A strong engineering extension is to test an actual supported protocol in an isolated environment, using public or synthetic test data only.

---
# References and further reading

[1] NIST. Module-Lattice-Based Key-Encapsulation Mechanism Standard. FIPS 203, 2024. https://doi.org/10.6028/NIST.FIPS.203

[2] NIST. Module-Lattice-Based Digital Signature Standard. FIPS 204, 2024. https://doi.org/10.6028/NIST.FIPS.204

[3] NIST. Stateless Hash-Based Digital Signature Standard. FIPS 205, 2024. https://doi.org/10.6028/NIST.FIPS.205

[4] Cemile İnce. Comparative Performance Analysis of Classical and Post-Quantum Cryptography (FIPS 203/204) on ARMv8 IoT Devices Across NIST Security Levels. Turkish Journal of Nature and Science 15(2), 111–123, 2026. https://doi.org/10.46810/tdfd.1883893

[5] ScienceDirect record S2639527425000772. Requested link, not retrieved; bibliographic metadata unverified. https://www.sciencedirect.com/org/science/article/pii/S2639527425000772

[6] Cyprian Omukhwaya Sakwa and Fagen Li. Survey on post-quantum cryptography implementations and deployment challenges. Computer Science Review 61, 100975, 2026. https://doi.org/10.1016/j.cosrev.2026.100975

[7] Yi-Kai Liu and Dustin Moody. Post-quantum cryptography and the quantum future of cybersecurity. Physical Review Applied 21, 040501, 2024. https://doi.org/10.1103/PhysRevApplied.21.040501

[8] OpenSSL Project. OpenSSL 3.5 pkeyutl documentation. https://docs.openssl.org/3.5/man1/openssl-pkeyutl/

[9] Josefsson and Liusvaara. Edwards-Curve Digital Signature Algorithm (EdDSA). RFC 8032, 2017. https://www.rfc-editor.org/rfc/rfc8032

[10] NIST. Recommendation for Key Management: Part 1 – General. SP 800-57 Part 1 Rev. 5, 2020. https://doi.org/10.6028/NIST.SP.800-57pt1r5

Source verification date: 26 December 2026. Consult official publication pages for errata and subsequent revisions. Full access details and requested original links appear in the evidence register.
