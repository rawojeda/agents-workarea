# Code pitfalls

Short checklist for phase 3 of the PR review playbook.
Apply to every diff; read the full file at the PR head for context before flagging.

New items arrive via `lessons/lessons-inbox.md`; do not invent more.

---

## Correctness

- [REPORTED] **Unchecked casts**: casting without an `instanceof` guard; a type other than expected throws `ClassCastException`.
- [REPORTED] **Missing null checks**: NPE on map lookups (`Map.get` returning `null`) or on external input that may not be present.

## Performance

- [REPORTED] **Unbounded retries or loops**: a retry loop or iteration without a cap that could consume all threads or CPU under adversarial or unexpected input (accidental DoS).
- [REPORTED] **Resource leaks**: streams, connections, locks or other `Closeable`s opened but not closed in all paths (missing try-with-resources or finally).

## Security

- [REPORTED] **Sensitive data in logs**: tokens, passwords, private keys, session IDs or PII written to a logger at any level.
- [REPORTED] **Caches or thread pools without bounds**: unbounded `HashMap`/`ConcurrentHashMap` used as a cache, or thread pools without a size limit, that grow without eviction under load.
- [REPORTED] **Edge-case validation of inputs**: received values and types not checked for edge cases (boundaries, empty/null, unexpected type) before use.
- [REPORTED] **Edge-case test coverage**: edge cases not covered well enough by tests, so a later change can break them without anything failing.
