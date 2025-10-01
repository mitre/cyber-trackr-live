# Publishing Python Client to PyPI

Quick guide for publishing the cyber-trackr-live Python client to PyPI.

## Initial Setup (One Time)

### 1. Create PyPI Account
1. Go to https://pypi.org/account/register/
2. Verify email
3. Enable 2FA (required)

### 2. Create TestPyPI Account (for testing)
1. Go to https://test.pypi.org/account/register/
2. Separate account from main PyPI

### 3. Generate API Tokens

**TestPyPI token:**
1. https://test.pypi.org/manage/account/token/
2. Create token with scope: "Entire account"
3. Save as `PYPI_TEST_TOKEN`

**PyPI token:**
1. https://pypi.org/manage/account/token/
2. Create token with scope: "Entire account" (or project-specific after first publish)
3. Save as `PYPI_TOKEN`

### 4. Add to GitHub Secrets
```bash
# Go to your repo:
# Settings → Secrets and variables → Actions → New repository secret

# Add these secrets:
PYPI_TOKEN=pypi-...
PYPI_TEST_TOKEN=pypi-...
```

## Manual Publishing (First Time)

### 1. Build the Package

```bash
cd python_client/cyber_trackr_client

# Install build tools
pip install build twine

# Build the package
python -m build

# Check the build
ls dist/
# Should see:
# cyber_trackr_live-1.0.3-py3-none-any.whl
# cyber_trackr_live-1.0.3.tar.gz
```

### 2. Test on TestPyPI First

```bash
# Upload to TestPyPI
python -m twine upload --repository testpypi dist/*
# Enter your TestPyPI credentials

# Test installation
pip install --index-url https://test.pypi.org/simple/ cyber-trackr-live

# Test it works
python -c "from cyber_trackr_helper import CyberTrackrHelper; print('Success!')"
```

### 3. Publish to Real PyPI

```bash
# Upload to PyPI
python -m twine upload dist/*
# Enter your PyPI credentials

# Verify
pip install cyber-trackr-live
python -c "from cyber_trackr_helper import CyberTrackrHelper; print('Published!')"
```

## Automated Publishing (GitHub Actions)

The `.github/workflows/python-release.yml` workflow will automatically publish when you push a git tag.

### Trigger Automated Release

```bash
# Make sure everything is committed
git status

# Tag the release
git tag -a v1.0.3 -m "Release Python client v1.0.3"

# Push the tag
git push origin v1.0.3

# GitHub Actions will:
# 1. Run tests
# 2. Build package
# 3. Publish to PyPI (using PYPI_TOKEN secret)
# 4. Create GitHub release
```

## Transfer to MITRE Organization Later

When PyPI approves MITRE for their open source/non-profit program:

### 1. Create MITRE PyPI Organization
- PyPI may have special programs for verified organizations
- Check: https://pypi.org/help/#organization

### 2. Transfer Package Ownership

```bash
# From PyPI web interface:
# 1. Go to: https://pypi.org/manage/project/cyber-trackr-live/collaboration/
# 2. Add MITRE org as owner
# 3. Remove your personal account (optional)
```

### 3. Update Package Metadata

```toml
# pyproject.toml
authors = ["MITRE Corporation <saf@mitre.org>"]

# Add to description
"Published by MITRE Corporation"
```

### 4. Update GitHub Secrets

Transfer `PYPI_TOKEN` to MITRE org token.

## PyPI Programs to Research

**Open Source Program:**
- May provide verified badges
- Organization accounts
- Enhanced support

**Non-Profit Program:**
- Special pricing/features
- MITRE qualifies as a non-profit research organization

**Contacts:**
- Check PyPI documentation: https://pypi.org/help/
- Email PyPI admins about programs
- Look for "verified publisher" or "organization" programs

## Quick Reference

```bash
# Build
cd python_client/cyber_trackr_client
python -m build

# Test locally
pip install -e .

# Publish to TestPyPI
twine upload --repository testpypi dist/*

# Publish to PyPI
twine upload dist/*

# Clean build artifacts
rm -rf dist/ build/ *.egg-info
```

## Troubleshooting

**Package already exists:**
- You can only upload each version once
- Bump version in openapi/openapi.yaml
- Regenerate client
- Build and upload new version

**Authentication failed:**
- Make sure you're using API token, not password
- Username is: `__token__`
- Password is: your token (starting with `pypi-`)

**Missing dependencies:**
```bash
pip install build twine
```

**Wrong package structure:**
Make sure you're in `python_client/cyber_trackr_client/` directory when building.
