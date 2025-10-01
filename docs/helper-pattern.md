# Helper Library Pattern - Multi-Language Implementation Guide

This document describes how to implement consistent helper methods across all client languages while keeping each language idiomatic.

## Philosophy

1. **Generated client = low-level API wrapper** (auto-generated, never edited)
2. **Helper library = high-level convenience layer** (hand-written, language-idiomatic)
3. **Shared logic defined in one place** (this document)
4. **Implementation follows language conventions**

## Core Helper Methods

All client languages should implement these helper methods:

### 1. Document Filtering

#### `list_stigs()` / `listStigs()` / `ListSTIGs()`
**Purpose:** Return only STIGs (exclude SRGs)
**Logic:**
```python
# Pseudocode
def list_stigs():
    all_docs = client.list_all_documents()
    return filter(all_docs, lambda name: not is_srg(name))
```

#### `list_srgs()` / `listSRGs()` / `ListSRGs()`
**Purpose:** Return only SRGs (exclude STIGs)
**Logic:**
```python
def list_srgs():
    all_docs = client.list_all_documents()
    return filter(all_docs, lambda name: is_srg(name))
```

#### `is_srg(name)` / `isSRG(name)` / `IsSRG(name)`
**Purpose:** Determine if a document name is an SRG
**Logic:**
```python
def is_srg(name):
    return (
        'Security_Requirements_Guide' in name or
        '(SRG)' in name or
        name.endswith('SRG')
    )
```

### 2. Batch Fetching with Progress

#### `fetch_complete_stig()` / `fetchCompleteStig()` / `FetchCompleteSTIG()`
**Purpose:** Fetch a STIG with all requirement details (not just summaries)
**Parameters:**
- `name` (string): STIG name
- `version` (string): Version number
- `release` (string): Release number
- `delay` (float, optional): Delay between API calls in seconds (default: 0.1)
- `progress_callback` (function, optional): Called for each requirement fetched

**Logic:**
```python
def fetch_complete_stig(name, version, release, delay=0.1, progress_callback=None):
    # Get base document
    doc = client.get_document(name, version, release)

    if not doc.requirements:
        return doc

    total = len(doc.requirements)

    # Fetch detailed data for each requirement
    for index, vuln_id in enumerate(doc.requirements.keys()):
        if progress_callback:
            progress_callback(index + 1, total, vuln_id)

        try:
            detailed = client.get_requirement(name, version, release, vuln_id)
            doc.requirements[vuln_id] = detailed

            # Rate limiting
            if delay > 0 and index < total - 1:
                sleep(delay)
        except Exception as e:
            warn(f"Failed to fetch {vuln_id}: {e}")

    return doc
```

### 3. Document Search

#### `search_documents(keyword, type)` / `searchDocuments(keyword, type)`
**Purpose:** Search for documents by keyword
**Parameters:**
- `keyword` (string): Search term
- `type` (enum): 'all', 'stig', or 'srg'

**Logic:**
```python
def search_documents(keyword, type='all'):
    all_docs = client.list_all_documents()

    # Filter by type first
    if type == 'stig':
        docs = filter(all_docs, lambda name: not is_srg(name))
    elif type == 'srg':
        docs = filter(all_docs, lambda name: is_srg(name))
    else:
        docs = all_docs

    # Filter by keyword (case-insensitive)
    keyword_lower = keyword.lower()
    return filter(docs, lambda name: keyword_lower in name.lower())
```

### 4. ID Parsing Helpers

#### `parse_v_id(v_id)` / `parseVID(vID)` / `ParseVID(vID)`
**Purpose:** Extract numeric portion from V-ID
**Example:** `V-214518` → `214518`

#### `parse_sv_id(sv_id)` / `parseSVID(svID)` / `ParseSVID(svID)`
**Purpose:** Parse SV-ID into components
**Example:** `SV-214518r997541_rule` → `{number: 214518, revision: 997541, type: 'rule'}`

#### `parse_srg_id(srg_id)` / `parseSRGID(srgID)` / `ParseSRGID(srgID)`
**Purpose:** Parse SRG-ID into components
**Example:** `SRG-NET-000015-ALG-000016` → `{category: 'NET', number: 15, subcategory: 'ALG', subnumber: 16}`

---

## Language-Specific Implementation Examples

### Ruby (Current Implementation)
```ruby
# lib/cyber_trackr_helper.rb
module CyberTrackrHelper
  class Client
    def initialize(config = {})
      @api_client = CyberTrackrClient::ApiClient.default
      @documents_api = CyberTrackrClient::DocumentsApi.new(@api_client)
    end

    def list_stigs
      all_docs = @documents_api.list_all_documents
      all_docs.reject { |name, _versions| is_srg?(name) }
    end

    def is_srg?(name)
      name_str = name.to_s
      name_str.include?('Security_Requirements_Guide') ||
        name_str.include?('(SRG)') ||
        name_str.end_with?('SRG')
    end
  end
end
```

### Python (Proposed)
```python
# python_client/cyber_trackr_helper.py
from typing import Optional, Callable, Dict, Any
from cyber_trackr_client import ApiClient, Configuration
from cyber_trackr_client.api import DocumentsApi
import time

class CyberTrackrHelper:
    """High-level helper methods for cyber.trackr.live API."""

    def __init__(self, config: Optional[Configuration] = None):
        if config is None:
            config = Configuration()
            config.host = "https://cyber.trackr.live/api"

        self.api_client = ApiClient(config)
        self.documents_api = DocumentsApi(self.api_client)

    def list_stigs(self) -> Dict[str, Any]:
        """List only STIGs (excludes SRGs)."""
        all_docs = self.documents_api.list_all_documents()
        return {
            name: versions
            for name, versions in all_docs.items()
            if not self.is_srg(name)
        }

    def list_srgs(self) -> Dict[str, Any]:
        """List only SRGs (excludes STIGs)."""
        all_docs = self.documents_api.list_all_documents()
        return {
            name: versions
            for name, versions in all_docs.items()
            if self.is_srg(name)
        }

    @staticmethod
    def is_srg(name: str) -> bool:
        """Check if document name is an SRG."""
        return (
            'Security_Requirements_Guide' in name or
            '(SRG)' in name or
            name.endswith('SRG')
        )

    def fetch_complete_stig(
        self,
        name: str,
        version: str,
        release: str,
        delay: float = 0.1,
        progress_callback: Optional[Callable[[int, int, str], None]] = None
    ) -> Dict[str, Any]:
        """
        Fetch complete STIG with all requirement details.

        Args:
            name: STIG name
            version: Version number
            release: Release number
            delay: Delay between API calls in seconds
            progress_callback: Called as progress_callback(current, total, vuln_id)

        Returns:
            Complete STIG document with detailed requirements
        """
        # Get base document
        doc = self.documents_api.get_document(name, version, release)
        doc_dict = doc.to_dict()

        if not doc_dict.get('requirements'):
            return doc_dict

        total = len(doc_dict['requirements'])

        # Fetch detailed data for each requirement
        for index, vuln_id in enumerate(doc_dict['requirements'].keys()):
            if progress_callback:
                progress_callback(index + 1, total, vuln_id)

            try:
                detailed = self.documents_api.get_requirement(
                    name, version, release, vuln_id
                )
                doc_dict['requirements'][vuln_id] = detailed.to_dict()

                # Rate limiting
                if delay > 0 and index < total - 1:
                    time.sleep(delay)
            except Exception as e:
                print(f"Warning: Failed to fetch {vuln_id}: {e}")

        return doc_dict
```

### Go (Proposed)
```go
// go_client/helper/helper.go
package helper

import (
    "strings"
    "time"

    client "github.com/mitre/cyber-trackr-live/client"
)

type CyberTrackrHelper struct {
    client *client.APIClient
}

func NewHelper(cfg *client.Configuration) *CyberTrackrHelper {
    if cfg == nil {
        cfg = client.NewConfiguration()
        cfg.Host = "cyber.trackr.live"
        cfg.Scheme = "https"
    }

    return &CyberTrackrHelper{
        client: client.NewAPIClient(cfg),
    }
}

func (h *CyberTrackrHelper) ListSTIGs(ctx context.Context) (map[string]interface{}, error) {
    allDocs, _, err := h.client.DocumentsAPI.ListAllDocuments(ctx).Execute()
    if err != nil {
        return nil, err
    }

    stigs := make(map[string]interface{})
    for name, versions := range allDocs {
        if !IsSRG(name) {
            stigs[name] = versions
        }
    }
    return stigs, nil
}

func IsSRG(name string) bool {
    return strings.Contains(name, "Security_Requirements_Guide") ||
           strings.Contains(name, "(SRG)") ||
           strings.HasSuffix(name, "SRG")
}

type ProgressCallback func(current, total int, vulnID string)

func (h *CyberTrackrHelper) FetchCompleteSTIG(
    ctx context.Context,
    name, version, release string,
    delay time.Duration,
    callback ProgressCallback,
) (map[string]interface{}, error) {
    // Implementation follows same pattern as Python
    // ...
}
```

### TypeScript (Proposed)
```typescript
// typescript_client/src/helper.ts
import {
  ApiClient,
  Configuration,
  DocumentsApi
} from './generated';

export interface ProgressCallback {
  (current: number, total: number, vulnId: string): void;
}

export class CyberTrackrHelper {
  private documentsApi: DocumentsApi;

  constructor(config?: Configuration) {
    const apiConfig = config || new Configuration({
      basePath: 'https://cyber.trackr.live/api'
    });

    this.documentsApi = new DocumentsApi(apiConfig);
  }

  async listStigs(): Promise<Record<string, any>> {
    const allDocs = await this.documentsApi.listAllDocuments();

    return Object.fromEntries(
      Object.entries(allDocs).filter(([name]) => !this.isSrg(name))
    );
  }

  isSrg(name: string): boolean {
    return (
      name.includes('Security_Requirements_Guide') ||
      name.includes('(SRG)') ||
      name.endsWith('SRG')
    );
  }

  async fetchCompleteStigt(
    name: string,
    version: string,
    release: string,
    options?: {
      delay?: number;
      onProgress?: ProgressCallback;
    }
  ): Promise<any> {
    // Implementation follows same pattern
  }
}
```

---

## Testing Requirements

Each helper library must include tests for:

1. **SRG Detection**
   - Test known SRG names return true
   - Test known STIG names return false
   - Test edge cases

2. **Filtering**
   - Verify list_stigs excludes SRGs
   - Verify list_srgs excludes STIGs
   - Test with empty results

3. **Batch Fetching**
   - Test fetch_complete_stig completes successfully
   - Test progress callback is invoked
   - Test rate limiting (delay parameter)
   - Test error handling for individual requirement failures

4. **Search**
   - Test case-insensitive matching
   - Test type filtering (all/stig/srg)

---

## Documentation Requirements

Each language client should include:

1. **README** - Quick start with helper examples
2. **API docs** - Generated from code comments
3. **Examples** - Common use cases
4. **Link to this pattern doc** - For reference implementation

---

## Maintenance Process

When adding new helper methods:

1. Update this document first (source of truth)
2. Implement in Ruby (reference implementation)
3. Implement in other languages (following patterns above)
4. Add tests for all languages
5. Update documentation

---

## Why This Approach?

✅ **Language-idiomatic:** Each language uses its conventions
✅ **Type-safe:** Leverages language type systems
✅ **Maintainable:** Logic documented in one place
✅ **Testable:** Can unit test helper methods
✅ **Flexible:** Can optimize per language
✅ **No code generation complexity:** Hand-written, readable code
