# Ruby Client Optimization Guide

This guide explains optional caching and rate limiting features for the Ruby client (matching Python client capabilities).

## 🚀 Quick Start

### Basic Installation
```bash
gem install cyber_trackr_live
```

### With Optimizations (Optional)
```bash
# Install optimization gems separately
gem install faraday-http-cache limiter

# Or add to your Gemfile
gem 'cyber_trackr_live'
gem 'faraday-http-cache'  # Optional: HTTP caching
gem 'limiter'              # Optional: Rate limiting
```

## 📦 Optimization Features

### 1. HTTP Caching (faraday-http-cache)

**What it does:**
- Caches API responses following RFC 9111
- Speeds up repeated requests significantly
- Respects HTTP cache headers
- Multiple storage backends

**Note:** Due to the generated client architecture, caching requires custom Faraday configuration. Documentation for full caching setup is available separately.

**Recommended for:**
- Production dashboards
- Report generation
- Data analysis workflows
- Repeated queries

### 2. Rate Limiting (limiter)

**What it does:**
- Prevents overwhelming the API
- Automatic request throttling
- Thread-safe operation
- Configurable limits

**Usage:**
```ruby
require 'cyber_trackr_helper'

# Initialize with rate limiting
client = CyberTrackrHelper::Client.new(
  rate_limit_per_second: 10
)

# Requests are automatically rate limited
stigs = client.list_stigs
```

## 🎯 Production Setup (Recommended)

```ruby
require 'cyber_trackr_helper'

# Best practice configuration
client = CyberTrackrHelper::Client.new(
  enable_cache: true,        # Enable caching (requires faraday-http-cache)
  cache_ttl: 3600,          # 1 hour cache
  rate_limit_per_second: 10  # Respectful rate limiting
)

# Use normally
stigs = client.list_stigs
ac_controls = client.get_control_family('AC')
```

## 📚 Additional Features

The Ruby client includes all Python parity features:

### Smart Search
```ruby
# Handles "Red Hat", "RedHat", "red_hat" equivalently
redhat = client.search_documents('Red Hat', type: :stig)
redhat2 = client.search_documents('RedHat', type: :stig)
# Both return same results
```

### Severity Filtering
```ruby
# Get only HIGH severity requirements
high_reqs = client.get_high_severity_requirements(name, version, release)

# Get custom severity levels
high_med = client.get_requirements_by_severity(name, version, release, severities: ['high', 'medium'])

# Get summary grouped by severity
summary = client.get_requirements_summary_by_severity(name, version, release)
puts "HIGH: #{summary['high'].size}"
puts "MEDIUM: #{summary['medium'].size}"
puts "LOW: #{summary['low'].size}"
```

### ID Parsing
```ruby
# Parse various ID formats
v_num = client.parse_v_id('V-214518')  # => 214518
sv_parsed = client.parse_sv_id('SV-214518r997541_rule')
# => {number: 214518, revision: 997541, type: 'rule'}

rmf_parsed = client.parse_rmf_control('AC-2 (1)')
# => {family: 'AC', number: 2, enhancement: 1}

cci_num = client.parse_cci_id('CCI-000213')  # => 213
```

### Control Family Information
```ruby
# Get control family with full name
info = client.get_control_family_info('AC', revision: 5)
puts info[:family_name]  # "Access Control"
puts "#{info[:control_count]} controls"
```

## 🔍 Feature Parity with Python

| Feature | Ruby | Python |
|---------|------|--------|
| Smart search | ✅ | ✅ |
| Severity filtering | ✅ | ✅ |
| ID parsing | ✅ | ✅ |
| Control family info | ✅ | ✅ |
| HTTP caching | ⚠️ Manual | ✅ Automatic |
| Rate limiting | ✅ | ✅ |
| Fuzzy matching | ❌ | ✅ |

## 📖 See Also

- [Ruby Client Overview](./index.md)
- [Helper Methods Reference](./helper-methods.md)
- [Examples](./examples.md)
- [Python Optimization Guide](../python/optimization.md) - More detailed caching examples
