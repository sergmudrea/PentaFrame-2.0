---
###CONTRIBUTING.md

markdown
# Contributing to PentaFrame

Thanks for your interest! We welcome help of any kind: code, docs, testing, design.

## How to start

1. **Fork** the repository and clone it.
2. Create a branch: `git checkout -b feature/your-feature`
3. Make your changes and **check the code** (we use basic `pylint` without strict rules).
4. Commit with a clear message.
5. Open a Pull Request against the `main` branch.

## Guidelines

- **Python 3.7+**, no exotic constructs.
- New detectors must be classes that inherit from `ModuleDetector`.
- Configuration is strictly via YAML – no hardcoding.
- Add comments for non‑obvious decisions.

## Need help?

Open an Issue with the `help wanted` tag or join our Telegram chat @pentaframe_dev (coming soon).

## Recognition

Every contributor will be added to the README authors section.