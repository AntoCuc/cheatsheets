# Miniconda 3 - Conda Cheat Sheet

## Overview

Conda is a cross-platform package, dependency and environment
management system.

| Property | Value |
|---|---|
| Distribution | Miniconda 3 |
| Reference Conda version | 26.10.0 |
| Release date | 2026-11-06 |
| Last reviewed | 2026-11-30 |
| Example Python version | 3.12 |
| Platforms | Windows, Linux, macOS |
| Default solver | Rattler |

## Table of Contents

- [General Commands](#general-commands)
- [Environment Management](#environment-management)
- [Package Management](#package-management)
- [Channel Management](#channel-management)
- [Environment Export and Import](#environment-export-and-import)
- [Revision History and Rollback](#revision-history-and-rollback)
- [Shell Initialisation](#shell-initialisation)
- [Configuration](#configuration)
- [Pip Integration](#pip-integration)
- [Cache Management](#cache-management)
- [Troubleshooting](#troubleshooting)
- [DevOps and CICD](#devops-and-cicd)
- [Best Practices](#best-practices)
- [References](#references)

## General Commands

| Command | Description |
|---|---|
| `conda --version` | Display installed Conda version |
| `conda info` | Display installation information |
| `conda info --all` | Display detailed information |
| `conda --help` | Display general help |
| `conda install --help` | Display command-specific help |
| `conda update -n base conda` | Update Conda |
| `conda install -n base conda=26.10.0` | Install a specific Conda version |

## Environment Management

| Command | Description |
|---|---|
| `conda env list` | List environments |
| `conda info --envs` | List environments and paths |
| `conda create -n myenv` | Create an environment |
| `conda create -n myenv python=3.12` | Create an environment with a specific Python version |
| `conda activate myenv` | Activate an environment |
| `conda deactivate` | Deactivate the current environment |
| `conda create -n newenv --clone myenv` | Clone an environment |
| `conda rename -n myenv newenv` | Rename an inactive environment |
| `conda env remove -n myenv` | Delete an environment |
| `conda create -p ./env python=3.12` | Create a path-based environment |
| `conda activate ./env` | Activate a path-based environment |
| `conda run -n myenv python app.py` | Execute without activating |

### Create a Python Environment

```bash
conda create -n myproject python=3.12
conda activate myproject
python --version
```

### Delete an Environment

```bash
conda deactivate
conda env remove -n myproject
```

## Package Management

| Command | Description |
|---|---|
| `conda list` | List installed packages |
| `conda list -n myenv` | List packages in an environment |
| `conda search numpy` | Search for a package |
| `conda search numpy --info` | Display package information |
| `conda install numpy` | Install a package |
| `conda install numpy pandas flask` | Install multiple packages |
| `conda install numpy=1.26.4` | Install a specific version |
| `conda install "numpy>=1.26,<2"` | Install within a version range |
| `conda install -n myenv numpy` | Install into a specific environment |
| `conda update numpy` | Update a package |
| `conda update --all` | Update all packages |
| `conda remove numpy` | Remove a package |
| `conda install numpy --dry-run` | Preview installation |
| `conda install numpy -y` | Install without confirmation |
| `conda install --force-reinstall numpy` | Reinstall a package |

## Channel Management

Channels are repositories from which Conda retrieves packages.

| Channel | Description |
|---|---|
| `defaults` | Anaconda default repositories |
| `conda-forge` | Community-maintained repository |
| `bioconda` | Bioinformatics packages |

| Command | Description |
|---|---|
| `conda config --show channels` | List configured channels |
| `conda config --add channels conda-forge` | Add a channel |
| `conda config --remove channels conda-forge` | Remove a channel |
| `conda install -c conda-forge numpy` | Install from a preferred channel |
| `conda search -c conda-forge numpy` | Search a preferred channel |
| `conda config --set channel_priority strict` | Enable strict channel priority |
| `conda config --show-sources` | Display configuration sources |

### Use Conda Forge Exclusively

```bash
conda create -n myenv \
    --override-channels \
    -c conda-forge \
    python=3.12 numpy pandas
```

## Environment Export and Import

| Command | Description |
|---|---|
| `conda env export > environment.yml` | Export environment |
| `conda env export --from-history > environment.yml` | Export explicitly requested Conda dependencies |
| `conda env export --no-builds > environment.yml` | Export without build identifiers |
| `conda env create -f environment.yml` | Recreate an environment |
| `conda env update -f environment.yml --prune` | Synchronise an environment |
| `conda list --explicit > spec.txt` | Export exact Conda package references |
| `conda create -n myenv --file spec.txt` | Recreate exact Conda packages |

### Modern Export Commands

```bash
# Export environment as YAML
conda export --format=environment-yaml --file=environment.yml

# Export explicitly requested dependencies
conda export --from-history --file=environment.yml

# Export exact Conda package references
conda export --format=explicit --file=spec.txt
```

> Explicit package specifications are generally platform-specific.
> History-based exports are more portable but may not capture
> packages installed directly through pip.

### Example environment.yml

```yaml
name: python-app

channels:
  - conda-forge
  - nodefaults

dependencies:
  - python=3.12
  - numpy
  - pandas
  - flask
  - pytest
  - pip
  - pip:
      - gunicorn
```

### Create Environment from YAML

```bash
conda env create -f environment.yml
conda activate python-app
```

### Update Environment from YAML

```bash
conda env update -f environment.yml --prune
```

## Revision History and Rollback

Conda maintains a history of package transactions.

| Command | Description |
|---|---|
| `conda list --revisions` | Display revision history |
| `conda install --revision 0` | Restore initial revision |
| `conda install --revision 3` | Restore revision 3 |
| `conda install --revision 3 --dry-run` | Preview rollback |

> Conda revision history does not reliably track or revert
> changes made directly through pip.

## Shell Initialisation

| Command | Description |
|---|---|
| `conda init` | Initialise supported default shells |
| `conda init bash` | Initialise Bash |
| `conda init zsh` | Initialise Zsh |
| `conda init powershell` | Initialise PowerShell |
| `conda init --all` | Initialise all supported shells |
| `conda init --reverse bash` | Reverse Bash initialisation |

Restart the terminal after initialising a shell.

### Linux - Manual Activation

For a typical Miniconda installation:

```bash
source ~/miniconda3/etc/profile.d/conda.sh
conda activate myenv
```

## Configuration

| Command | Description |
|---|---|
| `conda config --show` | Display configuration |
| `conda config --show-sources` | Display configuration sources |
| `conda config --describe` | Describe configuration options |
| `conda config --validate` | Validate configuration |
| `conda config --set auto_activate_base false` | Disable automatic base activation |
| `conda config --set auto_activate_base true` | Enable automatic base activation |
| `conda config --set channel_priority strict` | Enable strict channel priority |
| `conda config --show solver` | Display configured solver |
| `conda config --set solver libmamba` | Select libmamba solver |
| `conda config --set solver classic` | Select classic solver |
| `conda config --remove-key solver` | Restore default solver selection |

### Example .condarc

```yaml
channels:
  - conda-forge

channel_priority: strict
auto_activate_base: false
show_channel_urls: true
```

### Configuration File Locations

Common user-level configuration locations:

| Operating System | Location |
|---|---|
| Linux | `~/.condarc` |
| macOS | `~/.condarc` |
| Windows | `%USERPROFILE%\.condarc` |

Use the following command to identify actual configuration files:

```bash
conda config --show-sources
```

### Dependency Solvers

| Solver | Description |
|---|---|
| Rattler | Default solver from Conda 26.10.0 |
| libmamba | Alternative high-performance solver |
| classic | Traditional Conda solver |

Alternative solvers must be available in the Conda installation.

## Pip Integration

Install Conda packages first and use pip for additional packages
that are unavailable through the configured Conda channels.

```bash
conda activate myenv
conda install pip
```

| Command | Description |
|---|---|
| `python -m pip install requests` | Install a pip package |
| `python -m pip install -r requirements.txt` | Install requirements |
| `python -m pip list` | List pip-visible packages |
| `python -m pip freeze` | Display installed Python requirements |
| `python -m pip freeze > requirements.txt` | Export Python requirements |
| `python -m pip check` | Validate Python dependencies |
| `python -m pip uninstall requests` | Remove a pip package |

## Cache Management

| Command | Description |
|---|---|
| `conda clean --all` | Remove unused packages and caches |
| `conda clean --all --dry-run` | Preview cache cleanup |
| `conda clean --all -y` | Clean without confirmation |
| `conda clean --packages` | Remove unused cached packages |
| `conda clean --tarballs` | Remove cached package archives |
| `conda clean --index-cache` | Remove repository metadata cache |
| `conda clean --logfiles` | Remove log files |

## Troubleshooting

| Command | Description |
|---|---|
| `conda info --all` | Display diagnostic information |
| `conda doctor` | Check environment health |
| `conda doctor --fix` | Attempt to repair supported health issues |
| `conda config --validate` | Validate configuration |
| `conda list --show-channel-urls` | Identify package sources |
| `conda list --revisions` | Inspect package transactions |
| `conda clean --index-cache` | Clear repository metadata |
| `python --version` | Verify Python version |
| `python -m pip --version` | Verify pip installation |
| `python -m pip check` | Check Python dependency consistency |

### Identify Active Python Executable

Linux and macOS:

```bash
which python
which conda
echo $CONDA_DEFAULT_ENV
echo $CONDA_PREFIX
```

Windows PowerShell:

```powershell
where.exe python
Get-Command conda
$env:CONDA_DEFAULT_ENV
$env:CONDA_PREFIX
```

Cross-platform Python command:

```bash
python -c "import sys; print(sys.executable)"
```

### Verbose Logging

```bash
conda install numpy -v
conda install numpy -vv
conda install numpy -vvv
```

### Machine-Readable Output

Useful for scripting and automation.

```bash
conda info --json
conda list --json
conda env list --json
conda search numpy --json
```

## DevOps and CICD

### Non-Interactive Environment Provisioning

```bash
conda create -n build-env python=3.12 -y
conda install -n build-env pytest -y
```

### Execute Automated Tests

```bash
conda run -n build-env pytest
```

### Execute Application with Live Output

```bash
conda run --no-capture-output -n build-env python app.py
```

### Reproducible Build Workflow

```bash
# Provision environment
conda env create -f environment.yml

# Validate dependencies
conda run -n python-app python -m pip check

# Execute tests
conda run -n python-app pytest

# Execute application
conda run --no-capture-output -n python-app python app.py

# Remove environment
conda env remove -n python-app -y
```

### Export Platform-Specific Package Specifications

```bash
conda list -n python-app --explicit > spec-linux-64.txt
```

Run the export on the corresponding target platform.

### Recreate a Pinned Environment

```bash
conda create -n python-app \
    --file spec-linux-64.txt \
    -y
```

### Recommended .gitignore

```gitignore
# Conda environments
.conda/
env/
.venv/

# Python cache
__pycache__/
*.py[cod]

# Testing and coverage
.pytest_cache/
.coverage
htmlcov/

# Build artefacts
build/
dist/
*.egg-info/

# Local configuration and secrets
.env
.env.local
```

Commit environment definitions and appropriate lockfiles to
source control rather than the environments themselves.

## Best Practices

- Keep the base environment as clean as possible.
- Create a dedicated environment for each application.
- Disable automatic activation of the base environment.
- Store environment.yml in source control.
- Pin dependencies for production deployments.
- Use explicit specifications or lockfiles for reproducibility.
- Use strict channel priority.
- Avoid mixing package channels unnecessarily.
- Install Conda packages before pip packages.
- Prefer python -m pip over invoking pip directly.
- Use conda run for non-interactive CI/CD execution.
- Use --dry-run before significant dependency changes.
- Avoid uncontrolled package upgrades in production.
- Review repository licensing before organisational use.
- Keep Conda and its security dependencies up to date.
- Do not commit credentials or repository access tokens.

## References

- [Conda Documentation](https://docs.conda.io/)
- [Conda Command Reference](https://docs.conda.io/projects/conda/en/stable/commands/index.html)
- [Conda GitHub Repository](https://github.com/conda/conda)
- [Conda Release 26.10.0](https://github.com/conda/conda/releases/tag/26.10.0)
- [Miniconda Documentation](https://www.anaconda.com/docs/getting-started/miniconda/main)
- [Conda Forge](https://conda-forge.org/)
