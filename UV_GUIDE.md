# Using uv with EMR LLM Labelling

This guide explains how to use [uv](https://github.com/astral-sh/uv) - an extremely fast Python package installer and resolver - with this project.

## Why uv?

- ⚡ **10-100x faster** than pip
- 🔒 **Reliable** dependency resolution
- 🎯 **Drop-in replacement** for pip
- 📦 **Built-in virtual environment** management
- 🦀 **Written in Rust** for maximum performance

## Installation

### Install uv

**Windows:**
```powershell
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

**macOS/Linux:**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**Using pip (if you prefer):**
```bash
pip install uv
```

Verify installation:
```bash
uv --version
```

## Quick Start

### 1. Create Virtual Environment

```bash
cd e:/emr_llm_labelling
uv venv
```

This creates a `.venv` directory with a Python virtual environment.

### 2. Activate Virtual Environment

**Windows:**
```powershell
.venv\Scripts\activate
```

**macOS/Linux:**
```bash
source .venv/bin/activate
```

### 3. Install Dependencies

**Install from pyproject.toml (recommended):**
```bash
uv pip install -e .
```

**Or install from requirements.txt:**
```bash
uv pip install -r requirements.txt
```

### 4. Install Development Dependencies

```bash
uv pip install -e ".[dev]"
```

This installs pytest, black, and ruff for development.

## Common Commands

### Installing Packages

```bash
# Install a single package
uv pip install instructor

# Install multiple packages
uv pip install instructor pydantic openai

# Install with version constraints
uv pip install "instructor>=1.0.0"

# Install from requirements.txt
uv pip install -r requirements.txt

# Install in editable mode (for development)
uv pip install -e .
```

### Managing Dependencies

```bash
# List installed packages
uv pip list

# Show package information
uv pip show instructor

# Freeze dependencies
uv pip freeze > requirements.txt

# Uninstall a package
uv pip uninstall instructor

# Sync dependencies (install/uninstall to match requirements)
uv pip sync requirements.txt
```

### Virtual Environments

```bash
# Create a new virtual environment
uv venv

# Create with specific Python version
uv venv --python 3.12

# Create in a custom location
uv venv my-custom-venv

# Remove virtual environment
rm -rf .venv  # or manually delete the folder
```

## Project Workflow

### Initial Setup

```bash
# Clone the repository
git clone <repository-url>
cd emr_llm_labelling

# Create and activate virtual environment
uv venv
source .venv/bin/activate  # or .venv\Scripts\activate on Windows

# Install all dependencies
uv pip install -e ".[dev]"

# Set up environment variables
cp .env.example .env
# Edit .env with your configuration
```

### Daily Development

```bash
# Activate virtual environment
source .venv/bin/activate  # or .venv\Scripts\activate on Windows

# Install new package
uv pip install new-package

# Run your code
python example_workflow.py

# Run tests
pytest

# Format code
black src/

# Deactivate when done
deactivate
```

### Adding New Dependencies

1. **Add to pyproject.toml:**
```toml
[project]
dependencies = [
    "instructor>=1.0.0",
    "new-package>=1.0.0",  # Add here
]
```

2. **Install:**
```bash
uv pip install -e .
```

3. **Update requirements.txt (optional):**
```bash
uv pip freeze > requirements.txt
```

## Performance Comparison

Example installation times for this project:

| Tool | Time | Speed |
|------|------|-------|
| pip | ~30s | 1x |
| uv | ~3s | **10x faster** |

*Times may vary based on network and system*

## Advanced Usage

### Using uv with Different Python Versions

```bash
# Create venv with Python 3.11
uv venv --python 3.11

# Create venv with Python 3.12
uv venv --python 3.12
```

### Compile Dependencies

```bash
# Generate a locked requirements file
uv pip compile pyproject.toml -o requirements.lock

# Install from locked file
uv pip sync requirements.lock
```

### Cache Management

```bash
# Show cache directory
uv cache dir

# Clear cache
uv cache clean
```

## Troubleshooting

### "uv: command not found"

Make sure uv is in your PATH. Try:
```bash
# Restart your terminal
# Or manually add to PATH (location varies by OS)
```

### Virtual Environment Not Activating

**Windows:**
- Make sure you're using PowerShell or Command Prompt
- Try: `.venv\Scripts\activate.bat` (CMD) or `.venv\Scripts\Activate.ps1` (PowerShell)

**macOS/Linux:**
- Make sure you're using: `source .venv/bin/activate`
- Check file permissions: `chmod +x .venv/bin/activate`

### Package Installation Fails

```bash
# Try clearing cache
uv cache clean

# Try with verbose output
uv pip install -v package-name

# Fall back to pip if needed
pip install package-name
```

## Migrating from pip

If you're currently using pip, here's how to migrate:

1. **Keep requirements.txt** - uv can read it directly
2. **Create pyproject.toml** - Already done! ✅
3. **Replace pip commands** with uv:
   - `pip install` → `uv pip install`
   - `pip list` → `uv pip list`
   - `pip freeze` → `uv pip freeze`

That's it! uv is a drop-in replacement.

## Integration with IDEs

### VS Code

VS Code will automatically detect the `.venv` folder. Just:
1. Open Command Palette (Ctrl+Shift+P / Cmd+Shift+P)
2. Select "Python: Select Interpreter"
3. Choose `.venv/bin/python` (or `.venv\Scripts\python.exe` on Windows)

### PyCharm

1. Go to Settings → Project → Python Interpreter
2. Click the gear icon → Add
3. Select "Existing environment"
4. Browse to `.venv/bin/python` (or `.venv\Scripts\python.exe` on Windows)

## Resources

- [uv Documentation](https://github.com/astral-sh/uv)
- [uv GitHub](https://github.com/astral-sh/uv)
- [Astral (creators of uv and ruff)](https://astral.sh/)

## Summary

**Quick Reference:**

```bash
# Setup
uv venv                          # Create virtual environment
source .venv/bin/activate        # Activate (macOS/Linux)
.venv\Scripts\activate           # Activate (Windows)
uv pip install -e .              # Install project

# Daily use
uv pip install package-name      # Install package
uv pip list                      # List packages
uv pip freeze > requirements.txt # Save dependencies

# Development
uv pip install -e ".[dev]"       # Install with dev dependencies
pytest                           # Run tests
black src/                       # Format code
```

Happy coding with uv! 🚀
