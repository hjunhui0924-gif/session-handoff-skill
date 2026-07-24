# Contributing

Contributions are welcome through issues and pull requests.

## Development

1. Keep `skills/session-handoff/SKILL.md` focused and under 500 lines when practical.
2. Put deterministic file operations in scripts rather than asking the model to improvise them.
3. Preserve the core contract: concise but complete handoffs, at most two archives, no file-size limit, and no replacement before validation.
4. Add or update tests for behavioral changes.
5. Run `python scripts/validate.py` before opening a pull request.

Do not include credentials, private handoffs, customer data, or raw conversation exports in issues, tests, or examples.

