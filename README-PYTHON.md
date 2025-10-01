# cyber-trackr-live (Python Client)

Python client library for the [cyber.trackr.live](https://cyber.trackr.live) API - providing programmatic access to DISA STIGs, SRGs, RMF controls, CCIs, and SCAP data.

## 🚀 Installation

```bash
pip install cyber-trackr-live
```

## 📖 Quick Start

```python
from cyber_trackr_client import ApiClient, Configuration
from cyber_trackr_client.api import DocumentsApi, CCIApi, RMFControlsApi

# Configure the client
config = Configuration()
config.host = "https://cyber.trackr.live/api"

# Create API client
with ApiClient(config) as api_client:
    # Initialize API interfaces
    docs_api = DocumentsApi(api_client)
    cci_api = CCIApi(api_client)
    rmf_api = RMFControlsApi(api_client)

    # List all STIGs/SRGs
    documents = docs_api.list_all_documents()
    print(f"Found {len(documents)} documents")

    # Get a specific STIG
    stig = docs_api.get_document(
        name="Red_Hat_Enterprise_Linux_9_STIG",
        version="1",
        release="2"
    )
    print(f"STIG: {stig.title}")
    print(f"Requirements: {len(stig.requirements)}")

    # Get CCI details
    cci = cci_api.get_cci_by_id("CCI-000213")
    print(f"CCI: {cci.definition}")

    # List RMF controls
    controls = rmf_api.list_rmf_controls(revision=5)
    print(f"RMF Rev 5 controls: {len(controls)}")
```

## 📚 API Coverage

- **Documents API**: List and retrieve STIGs/SRGs with all requirements
- **CCI API**: Access Control Correlation Identifiers
- **RMF Controls API**: Risk Management Framework controls (Rev 4 & 5)
- **SCAP API**: Security Content Automation Protocol documents

## 🔗 Links

- **Full Documentation**: https://mitre.github.io/cyber-trackr-live/
- **OpenAPI Spec**: https://github.com/mitre/cyber-trackr-live/tree/main/openapi
- **Ruby Gem**: https://rubygems.org/gems/cyber_trackr_live
- **Issue Tracker**: https://github.com/mitre/cyber-trackr-live/issues

## 🧪 Development

```bash
# Install development dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Run linting
black .
flake8
mypy cyber_trackr_client

# Build package
python -m build
```

## 📄 License

Apache License 2.0 - see [LICENSE.md](https://github.com/mitre/cyber-trackr-live/blob/main/LICENSE.md)

## 🏢 About

Created and maintained by [MITRE Corporation](https://www.mitre.org/) as part of the Security Automation Framework (SAF).

---

*This is an unofficial, community-maintained project. Not affiliated with DISA or cyber.trackr.live.*
