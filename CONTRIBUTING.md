# Contributing to File Integrity Monitor

Thank you for your interest in contributing! Here's how you can help.

## How to Contribute

### Reporting Bugs

1. Check if the issue already exists in the [Issues](https://github.com/EsmailAlansi/File_Integrity_Monitor/issues) section.
2. If not, open a new issue with:
   - A clear and descriptive title.
   - Steps to reproduce the bug.
   - Expected vs. actual behavior.
   - Your OS and Python version.

### Suggesting Features

Open an issue with the **"Feature Request"** label and describe:
- The problem your feature would solve.
- Your proposed solution.

### Submitting Changes

1. **Fork** the repository.
2. Create a **feature branch**: `git checkout -b feature/your-feature-name`
3. **Commit** your changes with clear messages: `git commit -m "Add: description"`
4. **Push** to your fork: `git push origin feature/your-feature-name`
5. Open a **Pull Request** against the `main` branch.

## Code Style

- Follow **PEP 8** conventions.
- Use **type hints** where possible.
- Write **docstrings** for all public functions.
- Keep functions focused and modular.

## Project Structure

```
File-Integrity-Monitor/
├── main.py          # Interactive CLI menu
├── baseline.py      # Baseline creation logic
├── check.py         # Snapshot & comparison engine
├── report.py        # Text report generator
├── Baselines/       # Generated baseline JSON files
├── Reports/         # Generated reports (JSON & text)
├── USAGE.md         # Detailed usage guide
├── README.md        # Project overview
├── LICENSE          # MIT License
└── .gitignore       # Git ignore rules
```

## License

By contributing, you agree that your contributions will be licensed under the
[MIT License](LICENSE).
