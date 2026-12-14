## Summary

<!-- What does this change and why? -->

## Type of change

- [ ] Feature
- [ ] Bug fix
- [ ] Compatibility / anti-cheat / per-game guardrail
- [ ] Documentation / i18n
- [ ] CI / maintenance

## Related issue

<!-- e.g. Closes #123 -->

## Checklist

- [ ] `shellcheck` passes on all shebang-detected shell scripts (`bin/*`, `install.sh`)
- [ ] `python3 -m py_compile bin/steam-auto-sync bin/steam-auto-ui tests/*.py` passes
- [ ] `python3 -m unittest discover -s tests -v` passes
- [ ] `./bin/steam-auto-ui --check` and `./bin/steam-auto-run --doctor` run cleanly
- [ ] No hardcoded `/home/<user>` paths (use `$HOME`, `$XDG_*`, or `Path.home()`; tests may only use `/home/user`)
- [ ] No tracked `__pycache__/`, `*.pyc`, or `*.pyo`
- [ ] Docs updated (and `docs/i18n` if the change is user-facing)
- [ ] Code, comments, and commit messages are in English
