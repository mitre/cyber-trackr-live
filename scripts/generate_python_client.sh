#!/bin/bash
# Generate Python client from OpenAPI specification

set -e  # Exit on any error

echo "🐍 Generating Python client from OpenAPI specification..."
echo

# Check if OpenAPI spec exists
if [ ! -f "openapi/openapi.yaml" ]; then
    echo "❌ openapi/openapi.yaml not found"
    exit 1
fi

# Create a temporary directory for generation
TEMP_DIR="temp_python_generated"

# Remove existing temp directory
if [ -d "$TEMP_DIR" ]; then
    echo "🗑️  Removing existing temp directory..."
    rm -rf "$TEMP_DIR"
fi

# Extract version from OpenAPI spec
API_VERSION=$(grep "^  version:" openapi/openapi.yaml | sed 's/.*: //')
echo "📋 Using API version: $API_VERSION"

# Generate the client using Docker to temp directory
echo "📦 Generating Python client with OpenAPI Generator..."
docker run --rm \
    -v "${PWD}:/local" \
    openapitools/openapi-generator-cli generate \
    -i /local/openapi/openapi.yaml \
    -g python \
    -o /local/$TEMP_DIR \
    --additional-properties=packageName=cyber_trackr_client,projectName=cyber-trackr-live,packageVersion=$API_VERSION

echo "✅ Client generation complete"
echo

# Copy generated files to python_client directory
echo "📁 Moving generated client to python_client/..."
rm -rf python_client
mkdir -p python_client
cp -r "$TEMP_DIR"/* python_client/

# Clean up temp directory
rm -rf "$TEMP_DIR"

echo
echo "🎉 Python client generation complete!"
echo "   Client location: python_client/"
echo "   Package name: cyber_trackr_client"
echo "   Version: $API_VERSION"
