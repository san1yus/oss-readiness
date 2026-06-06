# Contributing

Thanks for considering a contribution.

## Good First Contributions

- Add a new readiness check for a common ecosystem.
- Improve an explanation message.
- Add tests for edge cases.
- Improve documentation for a setup path that was confusing.

## Local Setup

```powershell
python -m pip install -e .
python -m pytest
```

## Pull Request Guidelines

- Keep checks deterministic and local-only.
- Include tests for new behavior.
- Avoid adding runtime dependencies unless the benefit is clear.
- Explain why a new check belongs in a general readiness tool.

## Privacy

This project should not collect telemetry or inspect files outside the target repository path.
