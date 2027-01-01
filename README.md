# Manifest Guard Offline

[![Tests](https://github.com/syhien363-afk/manifest-guard-offline/actions/workflows/test.yml/badge.svg)](https://github.com/syhien363-afk/manifest-guard-offline/actions/workflows/test.yml)

An independent, standard-library-only Python tool to create deterministic SHA-256 file manifests and verify offline project handovers.

## Quick start

Requires Python 3.10+.

```bash
python -m pip install -e .
mkdir -p example-project
echo hello > example-project/hello.txt
manifest-guard create example-project manifest.json
manifest-guard verify example-project manifest.json --strict --report verification.json
```

Save the manifest **outside** the inspected directory. Keep the trusted manifest separate from the transferred files. `create` refuses to overwrite an existing manifest.

### Verification outcomes

- Exit code `0`: PASS, all recorded files match (and no unexpected files in `--strict` mode).
- Exit code `1`: FAIL, files are missing, changed, or unexpected in strict mode.
- Exit code `2`: ERROR, invalid input or unsafe filesystem/manifest conditions.

`--report` writes a machine-readable JSON report. No network calls, third-party runtime dependencies, or extraction of archives.

## Limitations

SHA-256 confirms file integrity **relative to a trusted manifest**, not authenticity or ownership. This utility is **not** a malware scanner, secrets scanner, signature verifier, or backup solution. Symbolic links are rejected. Do not use untrusted manifests as proof that a project is safe.

## Development

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
```

CI runs tests on Python 3.10, 3.12 and 3.13. Contributions are welcome; see [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md).

MIT licensed. Not affiliated with or endorsed by OpenAI. This public project contains no private LambVantage trading source code or credentials.
