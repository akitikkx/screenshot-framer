# Contributing to screenshot-framer

First off, thank you for considering contributing to `screenshot-framer`! It's people like you that make open source such a great community.

## Getting Started

1. **Fork the repository** and clone it locally.
2. **Set up a virtual environment** (recommended):
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```
3. **Install the library in editable mode**:
   ```bash
   pip install -e .
   ```

## Development Workflow

1. **Create a feature branch** from `main` (e.g., `feature/add-new-device-support` or `fix/text-scaling-bug`).
2. Make your changes in the `screenshot_framer/` directory.
3. **Run the test suite** to ensure nothing is broken and your new feature works:
   ```bash
   python3 -m unittest discover tests/
   ```
4. **Commit your changes**. Please write descriptive commit messages.

## Pull Request Process

1. Push your feature branch to your fork.
2. Open a Pull Request against the `main` branch.
3. Ensure the PR title clearly describes the changes.
4. The CI pipeline will automatically run the unit tests. If they fail, please fix the issues and push again.
5. Once approved, a maintainer will merge your PR.

## Reporting Bugs & Requesting Features

If you find a bug or have an idea for a new feature, please open an issue using the provided GitHub Issue Templates. Provide as much detail as possible, including your configuration file and OS/Python versions if it's a bug report.
