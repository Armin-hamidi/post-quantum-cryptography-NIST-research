# Evidence register — 26 December 2026

This is a focused narrative review of the seven requested links, not a systematic review. Sources are numbered consistently in the report. Normative specifications outrank performance claims. No numerical paper results are merged into the local benchmark.

| ID | Source | Access / use |
|---|---|---|
| [1] | [NIST FIPS 203 (2024)](https://csrc.nist.gov/pubs/fips/203/final), DOI 10.6028/NIST.FIPS.203 | Official publication page and indexed parameter Tables 2–3 inspected; direct PDF fetch blocked. |
| [2] | [NIST FIPS 204 (2024)](https://csrc.nist.gov/pubs/fips/204/final), DOI 10.6028/NIST.FIPS.204 | Official publication page and indexed Table 2 inspected; direct PDF fetch blocked. |
| [3] | [NIST FIPS 205 (2024)](https://csrc.nist.gov/pubs/fips/205/final), DOI 10.6028/NIST.FIPS.205 | Official publication page and indexed Section 11/Table 2 inspected; direct PDF fetch blocked. |
| [4] | Cemile İnce, [Comparative Performance Analysis of Classical and Post-Quantum Cryptography (FIPS 203/204) on ARMv8 IoT Devices Across NIST Security Levels](https://dergipark.org.tr/en/pub/tdfd/article/1883893), Turkish Journal of Nature and Science 15(2), 111–123 (2026), DOI [10.46810/tdfd.1883893](https://doi.org/10.46810/tdfd.1883893) | Full PDF accessible; methods, mapping, figures and discussion reviewed. |
| [5] | [ScienceDirect PII S2639527425000772](https://www.sciencedirect.com/org/science/article/pii/S2639527425000772) | Original and alternate path blocked; exact identifier search did not establish metadata. No findings attributed; excluded from synthesis pending access. |
| [6] | Cyprian Omukhwaya Sakwa & Fagen Li, [Survey on post-quantum cryptography implementations and deployment challenges](https://www.sciencedirect.com/science/article/abs/pii/S1574013726000833), Computer Science Review 61, 100975 (2026), DOI [10.1016/j.cosrev.2026.100975](https://doi.org/10.1016/j.cosrev.2026.100975) | Abstract, highlights and public preview inspected; full article not verified. |
| [7] | Yi-Kai Liu & Dustin Moody, [Post-quantum cryptography and the quantum future of cybersecurity](https://pmc.ncbi.nlm.nih.gov/articles/PMC11155471/), Physical Review Applied 21, 040501 (2024), DOI [10.1103/PhysRevApplied.21.040501](https://doi.org/10.1103/PhysRevApplied.21.040501) | Requested PDF blocked; indexed manuscript text and [NIST publication record](https://www.nist.gov/publications/post-quantum-cryptography-and-quantum-future-cybersecurity) available. |
| [8] | [OpenSSL 3.5 pkeyutl documentation](https://docs.openssl.org/3.5/man1/openssl-pkeyutl/) | Command interface, pure signatures and KEM operations. |
| [9] | [RFC 8032](https://www.rfc-editor.org/rfc/rfc8032) | Ed25519 encoding reference; supplemental reading. |
| [10] | [NIST SP 800-57 Part 1 Rev. 5](https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final) | Supplemental key-strength background; compare classical estimates cautiously. |

## Critical synthesis

[4] uses a cooled Raspberry Pi 4 and different libraries (OpenSSL and liboqs) to study resource costs across algorithm families. Its measurements motivate embedded benchmarking, not a universal ranking. Table 1 treats ML-DSA-44 as Level 1, but the FIPS 204 parameter set is category 2. RSA-3072 and RSA-4096 are not respectively equivalent to AES-192 and AES-256. Keep algorithm functionality, security assumptions, and actual security strength separate when reusing the work. [6] adds deployment context across platforms and protocols but is a secondary source and the visible excerpt cannot establish the detailed measurement conditions. [7] predates the final standards; it frames migration urgency and explores quantum technologies for key protection and trustworthy computation rather than providing a benchmark of final FIPS algorithms.

Check the official FIPS pages before deployment for corrections: FIPS 203 has a November 17, 2025 planning note, and FIPS 204 has a July 31, 2026 planning note. This project is limited to the original three standards and is not an exhaustive catalogue of all NIST PQC work as of 2026.

To complete the inaccessible source review: obtain [5] through the publisher or library, record title/authors/DOI and access date, read methods and results, note comparators and limitations, then update the evidence register and report. Never infer its conclusions from its identifier.
