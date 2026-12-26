# Migration playbook: hypothetical university infrastructure

## Scope and threat model

Assets: confidential student records, long-lived research data, public TLS endpoints, VPNs, software artifacts and embedded lab devices. Adversaries: passive traffic collectors, active network attackers and attackers who later obtain cryptographically relevant quantum capability. Exclude physical facility attacks; treat compromised hosts and signing keys as separate residual risks.

## Inventory template

| Asset | Crypto use | Retention | Owner | Dependency | Action |
|---|---|---|---|---|---|
| Research API | TLS key establishment | 10 years | Platform | TLS library/client | Test supported hybrid group |
| Firmware | Code signatures | 15 years | Device team | Boot ROM, update agent | Plan trust-anchor transition |
| Student records | At-rest data keys + wrapping | Policy-defined | Data team | KMS/HSM | Inspect asymmetric wrapping |
| VPN | Key exchange/authentication | Session + recorded traffic | Network | Gateway firmware | Interop test |

These are fictional assets, not an audit of a real university.

## Decision gates

1. Identify public-key dependencies, certificate chains, formats, supported providers, and lifetime. Record what data could be recorded today.
2. Prioritize using data lifetime plus migration lead time, compared with uncertain quantum-threat horizon. This is a risk tool, not a predicted date.
3. Choose standardized primitives within a protocol-supported configuration. A hybrid scheme must bind both component secrets and the negotiation transcript according to an established specification; do not concatenate keys ad hoc.
4. Run compatibility and performance tests: handshake latency, bytes on wire, failure rates, CPU, peak memory, power on actual embedded hardware, certificate size, logging, and recovery. No benchmark from this repository is a production capacity estimate.
5. Stage rollout with canaries, alert thresholds, peer capability tracking and documented rollback. Rollback must not silently downgrade an otherwise mandatory security policy.
6. Rotate keys, update trust anchors, document algorithm policy and cryptographic bill of materials. Keep incident response and cryptographic agility exercised.

## Acceptance criteria (illustrative, adapt to your service)

- Supported clients complete authenticated handshakes; negotiation failure does not silently fall back.
- Tampered artifacts and older versions are rejected by the update policy.
- Secret material is not logged, and key custody remains within approved boundaries.
- Protocol, implementation version, parameter set, and certificate chain are recorded.
- Latency and failure-rate budgets are tested with representative traffic; an accountable owner approves the deployment.

## Further research

Test ARMv8 and x86 under identical libraries and harness; add a native EVP benchmark, peak RSS and external power measurement; vary message sizes; evaluate TLS transcript and packet traces in an isolated lab; investigate side-channel resistance with specialized methods. Functional tests alone do not establish resistance to timing, cache or fault attacks.
