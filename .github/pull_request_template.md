## Summary

<!-- What does this change and why? -->

## Type of change

- [ ] Feature (`blood/`, `sap`, `machine.db`, `sap tui`, or UI)
- [ ] Bug fix
- [ ] Compatibility / anti-cheat / per-game guardrail
- [ ] Documentation (EN + RU)
- [ ] CI / maintenance

## Related issue

<!-- e.g. Closes #123 -->

## Checklist

- [ ] `cd blood && blood check && blood lint && blood test` passes (0 errors, 0 warnings, `pkg/verify` proofs green)
- [ ] `./scripts/check.sh` passes end-to-end (including `shellcheck -x`, `py_compile`, `share/rules.json` schema, isolated `install.sh`, and smoke checks)
- [ ] Privacy audit clean: zero hardcoded `/home/<user>`, usernames, emails, Steam64 IDs, private IPs/MACs, or static hardware/audio sink names
- [ ] No tracked `__pycache__/`, `*.pyc`, or `*.pyo`
- [ ] Docs updated (canonical EN docs under `docs/` and Russian guide `docs/i18n/cis/USER_GUIDE.ru.md` only)
- [ ] Code, comments, and commit messages are in English
