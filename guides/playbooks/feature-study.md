# Playbook: feature study

Covers: understanding how an existing feature works, without changing code.
Read when: asked "how does X work" across one or more repos.

## Steps

- [ ] Check `knowledge/<area>/` and `agent-notes/INDEX.md` for an existing write-up. Reuse it, but re-verify anything you rely on.
- [ ] Create a work item (`templates/HANDOFF.md`) if the study will take more than one session.
- [ ] Topic-specific guides in `agent-notes`: Jakarta EE Security / Soteria -> `reproducer-development/jakarta-ee-security-patterns.md`; management model, schema or stability levels -> the two version-bump guides.
- [ ] Find the entry points: public API first, then the implementation, then the config or subsystem wiring.
- [ ] Follow the dependency chain: `wildfly-elytron` -> `wildfly-core` (`elytron/` subsystem) -> `wildfly`.
- [ ] Read tests as documentation of intended behaviour.
- [ ] Tag every claim: `[VERIFIED]` read in code or ran it, `[REPORTED]`, `[INFERRED]`.
- [ ] Record class names with the repo and path, not line numbers (they drift).

## Output

Chat answer first. If it is durable, write `knowledge/<area>/<topic>.md`:

| Section | Content |
|---------|---------|
| Question | what was asked |
| Answer | short, with repo/path references |
| Flow | key classes in call order |
| Unverified | what you did not check |

Keep it free of versions and ports; point to where to read them. No private or embargoed details.
