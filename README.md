# ChunkLoom

[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-blue)](https://python.org) [![MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

Split large files into manageable pieces, verify every piece, and reassemble the original. Uses only Python's standard library; no account, cloud service, or API key.

![Workflow](assets/flow.svg)

## Quick start

```bash
python3 main.py split video.bin video-parts --chunk-size 25000000
python3 main.py verify video-parts
python3 main.py join video-parts video-restored.bin
```

Chunk size is in bytes (default: 8 MiB). The output directory must be empty. `join` refuses to overwrite an existing destination.

## Integrity

Each part has a SHA-256 digest in `manifest.json`; the manifest also stores the original file size and digest. `verify` checks presence, size and digest. Reassembly uses a temporary file and checks the final hash before creating the destination. Hashes detect accidental corruption, but are not a digital signature; keep the manifest in a trusted place.

## Requirements

Python 3.9+. No third-party packages.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## Contributing

Include a reproducible case and tests with behavior changes. Keep the core dependency-free.

## License

MIT. See [LICENSE](LICENSE).
