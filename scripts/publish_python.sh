#!/bin/bash
# Publish Python client to PyPI
#
# Usage:
#   ./scripts/publish_python.sh test    # Publish to TestPyPI
#   ./scripts/publish_python.sh         # Publish to PyPI

set -e

echo "🐍 Publishing Python client to PyPI"
echo

# Check if we're in the right directory
if [ ! -f "openapi/openapi.yaml" ]; then
    echo "❌ Must run from project root"
    exit 1
fi

# Change to Python client directory
cd python_client/cyber_trackr_client

# Clean old builds
echo "🧹 Cleaning old builds..."
rm -rf dist/ build/ *.egg-info cyber_trackr_api_client.egg-info
echo

# Install build tools if needed
echo "📦 Installing build tools..."
pip install --quiet --upgrade build twine
echo

# Build the package
echo "🔨 Building package..."
python -m build
echo

# Check the build
echo "✅ Build complete. Contents:"
ls -lh dist/
echo

# Verify package
echo "🔍 Verifying package..."
twine check dist/*
echo

# Determine repository
REPOSITORY="pypi"
if [ "$1" == "test" ]; then
    REPOSITORY="testpypi"
    echo "📤 Uploading to TestPyPI..."
    echo "   (Install with: pip install --index-url https://test.pypi.org/simple/ cyber-trackr-live)"
else
    echo "📤 Uploading to PyPI..."
    echo "   (Install with: pip install cyber-trackr-live)"
fi
echo

# Upload
if [ "$1" == "test" ]; then
    python -m twine upload --repository testpypi dist/*
else
    python -m twine upload dist/*
fi

echo
echo "🎉 Published successfully!"
echo
echo "Test installation:"
if [ "$1" == "test" ]; then
    echo "  pip install --index-url https://test.pypi.org/simple/ cyber-trackr-live"
else
    echo "  pip install cyber-trackr-live"
fi
echo
echo "Verify:"
echo "  python -c 'from cyber_trackr_helper import CyberTrackrHelper; print(\"✅ Working!\")'"
