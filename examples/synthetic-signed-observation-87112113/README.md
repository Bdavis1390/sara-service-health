# Synthetic signed-observation exchange

A standalone synthetic fixture for independent review; this is not a SARA release, BoundaryAttest conformance result, or native delivery receipt. All data are fictional and only public test keys are included. This is a newly frozen instance of the experiment, not the original ephemeral signatures.

- Source fixture commit: `87112113ce3967b383c02523a741cc060bed68d2` (recoverable from the included Git bundle).
- Archive SHA-256: `873b3e6ef17071f6a29201e8f232bb10902b12cecdc399c31f6425ef74275733`.
- Bundle SHA-256: `340d6503fda8ba9e0089debe811b32c1a157cf472f423c6443fc15ff9de73650`.

Extract the tarball into an isolated directory. Run `sha256sum -c Frozen-SHA256SUMS` and `python replay.py` using Python 3 and the cryptography package. Expected: nine observation dispositions and three raw-byte/absence checks. Do not regenerate the frozen payloads. The unsigned absence case has no receipt; a signed READ_ERROR has null hash and byte count. A signed match is not a native LANDED verdict.
