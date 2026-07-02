# Tests

E2E, integration, and unit tests for tooling and automation in this repository.

## Structure

```
tests/
├── e2e/          # End-to-end tests
├── integration/  # Integration tests
└── unit/         # Unit tests
```

> **Status:** the suites are not yet populated. Contributions welcome — good
> first targets are the setup config writers (`tools/setup/writers/`), a
> `mkdocs build --strict` smoke test, and the leak-scan gate
> (`tools/leak-scan.sh`).
