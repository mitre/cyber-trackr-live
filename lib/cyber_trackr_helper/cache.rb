# frozen_string_literal: true

# Caching utilities for cyber-trackr-live Ruby client
#
# Uses faraday-http-cache for RFC 9111 compliant HTTP caching
# Implements smart caching strategies for different endpoint types

begin
  require 'faraday/http_cache'
  CACHE_AVAILABLE = true
rescue LoadError
  CACHE_AVAILABLE = false
end

module CyberTrackrHelper
  # Cache configuration for different endpoint types
  class CacheConfig
    # Static reference data (changes rarely)
    RMF_CONTROLS_TTL = 86_400 # 24 hours
    CCI_LIST_TTL = 86_400 # 24 hours

    # Document lists (updated periodically)
    DOCUMENT_LIST_TTL = 3600 # 1 hour
    SCAP_LIST_TTL = 3600 # 1 hour

    # Individual documents (may be updated)
    DOCUMENT_DETAIL_TTL = 900 # 15 minutes
    REQUIREMENT_DETAIL_TTL = 900 # 15 minutes

    # Get recommended TTL for an API endpoint
    # @param path [String] API endpoint path
    # @return [Integer] TTL in seconds
    def self.ttl_for_endpoint(path)
      case path
      when %r{/rmf/}
        RMF_CONTROLS_TTL
      when %r{/cci$}, %r{/cci\?}
        CCI_LIST_TTL
      when %r{/stig$}, %r{/stig\?}
        DOCUMENT_LIST_TTL
      when %r{/scap$}, %r{/scap\?}
        SCAP_LIST_TTL
      when %r{/stig/.+/.+/.+/.+} # Specific requirement
        REQUIREMENT_DETAIL_TTL
      when %r{/stig/.+} # Document details
        DOCUMENT_DETAIL_TTL
      else
        3600 # Default: 1 hour
      end
    end
  end

  # Create configured Faraday connection with caching
  #
  # @param base_url [String] API base URL
  # @param cache_options [Hash] Caching configuration
  # @option cache_options [Object] :store Cache store (default: in-memory)
  # @option cache_options [Integer] :ttl Default TTL in seconds
  # @option cache_options [Logger] :logger Optional logger
  # @return [Faraday::Connection] Configured connection with caching
  def self.create_cached_connection(base_url, cache_options = {})
    unless CACHE_AVAILABLE
      warn 'faraday-http-cache not installed. Caching disabled.'
      warn 'Install with: gem install faraday-http-cache'
      return create_connection(base_url)
    end

    store = cache_options[:store] || ActiveSupport::Cache::MemoryStore.new
    logger = cache_options[:logger]

    Faraday.new(url: base_url) do |conn|
      # Add HTTP caching middleware
      conn.response :http_cache, store: store, logger: logger

      # Other middleware
      conn.request :multipart
      conn.request :url_encoded
      conn.response :follow_redirects
      conn.response :raise_error

      # Adapter must be last
      conn.adapter Faraday.default_adapter
    end
  end

  # Create regular Faraday connection without caching
  #
  # @param base_url [String] API base URL
  # @return [Faraday::Connection] Configured connection
  def self.create_connection(base_url)
    Faraday.new(url: base_url) do |conn|
      conn.request :multipart
      conn.request :url_encoded
      conn.response :follow_redirects
      conn.response :raise_error
      conn.adapter Faraday.default_adapter
    end
  end
end
