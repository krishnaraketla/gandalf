# Gandalf

**cache order** — the prompt is stable first, slow next, talk append-only, clock last, so a later move can reuse the prefix.

## Versions

- [full paste](docs/full-paste.md) — [full-paste-v1](.git/refs/tags/full-paste-v1)
  - gpt-6.2-sol: pass@1 23/24, pass@3 23/24, suite $2.13, month $21.26
  - gpt-5.4: pass@1 22/24, pass@3 22/24, suite $0.75, month $7.71
