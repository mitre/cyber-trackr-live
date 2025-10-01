# Changelog - Python Client

All notable changes to the cyber-trackr-live Python client will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Initial Python client generation from OpenAPI 3.1.1 specification
- Support for all API endpoints: Documents, CCI, RMF Controls, SCAP
- Comprehensive type hints using Pydantic v2
- Python 3.8+ support
- PyPI package publishing workflow
- pytest-based testing framework
- Black, flake8, mypy for code quality

### Documentation
- README-PYTHON.md with quick start guide
- API usage examples
- Development setup instructions

## Version History

The Python client version tracks the OpenAPI specification version defined in `openapi/openapi.yaml`.

For OpenAPI specification changes, see [CHANGELOG-OPENAPI.md](CHANGELOG-OPENAPI.md).
