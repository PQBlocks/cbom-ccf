# Security Policy

## Reporting a Vulnerability

If you discover a security vulnerability or parser crash in `pqblocks-cbom-ccf`, please report it responsibly instead of opening a public issue with exploit details.

- **Contact:** Govind Dubey (`govinddubeycse+pqblocks@gmail.com`)
- **Project:** [PQBlocks/cbom-ccf](https://github.com/PQBlocks/cbom-ccf)

Please include:
1. A minimal CycloneDX JSON payload or CLI invocation reproducing the issue.
2. The Python version and installed `pqblocks-cbom-ccf` version.
3. Expected versus observed behavior.

We will acknowledge receipt promptly and coordinate a fix and advisory before public disclosure.

## Supported Versions

| Version | Supported |
|---------|-----------|
| `0.1.x` | Yes |

## Scope Clarification

`pqblocks-cbom-ccf` performs metadata validation on parsed CycloneDX JSON documents. It does not implement cryptographic algorithms, handle secret keys, or provide FIPS 140-3 / CMVP certification.
