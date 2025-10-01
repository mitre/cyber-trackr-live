# Python Client - PyPI Publishing Setup

Quick setup guide for publishing to PyPI under your personal account (https://pypi.org/user/aaronlippold/).

## 📋 PyPI Trusted Publishing Setup (Recommended)

Trusted Publishing uses GitHub's OIDC to authenticate - no API tokens needed!

### Step 1: Configure on PyPI

1. Go to: https://pypi.org/manage/account/publishing/
2. Click "Add a new pending publisher"
3. Fill in the form:
   - **PyPI Project Name:** `cyber-trackr-live`
   - **Owner:** `mitre` (or your fork: `aaronlippold`)
   - **Repository name:** `cyber-trackr-live`
   - **Workflow name:** `python-release.yml`
   - **Environment name:** `pypi`

4. Click "Add"

### Step 2: Create GitHub Environment

1. Go to: https://github.com/mitre/cyber-trackr-live/settings/environments
2. Click "New environment"
3. Name: `pypi`
4. Add protection rules (optional but recommended):
   - Required reviewers (yourself)
   - Deployment branches: Only protected branches

### Step 3: Test Publishing

```bash
# Make sure you're on latest main
git pull origin main

# Create and push a tag
git tag -a v1.0.3-python-test -m "Test Python client publishing"
git push origin v1.0.3-python-test

# Watch GitHub Actions:
# https://github.com/mitre/cyber-trackr-live/actions
```

If successful, your package will appear at:
https://pypi.org/project/cyber-trackr-live/

## 🔄 Alternative: Manual Publishing (Backup Method)

If trusted publishing doesn't work immediately:

### 1. Create API Token

1. Go to: https://pypi.org/manage/account/token/
2. Create token with scope: "Entire account"
3. Copy token (starts with `pypi-`)

### 2. Publish Manually

```bash
cd python_client/cyber_trackr_client

# Build
python -m build

# Upload (will prompt for credentials)
python -m twine upload dist/*
# Username: __token__
# Password: pypi-AgEIcHlwaS5vcmc... (your token)
```

## 📦 Quick Publish Commands

```bash
# Test on TestPyPI first (recommended)
./scripts/publish_python.sh test

# Publish to real PyPI
./scripts/publish_python.sh
```

## ✅ Verification Checklist

After publishing:

- [ ] Visit https://pypi.org/project/cyber-trackr-live/
- [ ] Check package metadata is correct
- [ ] Test installation: `pip install cyber-trackr-live`
- [ ] Test import: `python -c "from cyber_trackr_helper import CyberTrackrHelper"`
- [ ] Check documentation links work
- [ ] Verify version number is correct

## 🔄 Transfer to MITRE Organization Later

When MITRE gets PyPI organization approval:

### 1. Research PyPI Programs
- **Open Source Program**: https://pypi.org/help/#organizations
- **Non-Profit Status**: Contact PyPI support
- MITRE qualifies as a 501(c)(3) non-profit research organization

### 2. Transfer Package
Once MITRE org is set up on PyPI:
1. Go to: https://pypi.org/manage/project/cyber-trackr-live/collaboration/
2. Invite `MITRE` organization as owner
3. They accept invitation
4. Optionally remove your personal account

### 3. Update Package Metadata
```toml
# pyproject.toml
authors = ["MITRE Corporation <saf@mitre.org>"]

[project.urls]
Organization = "https://www.mitre.org/"
```

### 4. Update GitHub Workflow
Change trusted publisher from personal account to MITRE org.

## 📝 PyPI Trusted Publishing Configuration

For the PyPI form, use these exact values:

```
PyPI Project Name:    cyber-trackr-live
Owner:               mitre
Repository name:      cyber-trackr-live
Workflow name:        python-release.yml
Environment name:     pypi
```

This tells PyPI: "Trust GitHub Actions from the `mitre/cyber-trackr-live` repository, specifically the `python-release.yml` workflow running in the `pypi` environment."

## 🎯 Ready to Publish!

Your Python client is ready. Just:

1. ✅ Configure trusted publisher on PyPI (form above)
2. ✅ Create `pypi` environment in GitHub
3. ✅ Push a tag
4. ✅ GitHub Actions publishes automatically!

No API tokens, no credentials in GitHub - just OIDC magic! ✨
