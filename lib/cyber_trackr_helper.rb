# frozen_string_literal: true

require_relative 'cyber_trackr_client'

# Optional optimization dependencies
begin
  require_relative 'cyber_trackr_helper/cache'
  require_relative 'cyber_trackr_helper/rate_limit'
rescue LoadError
  # Caching and rate limiting are optional
end

# Helper methods for the Cyber Trackr API
# Provides convenience methods on top of the generated client
#
# Features:
# - Document filtering (STIGs/SRGs)
# - Smart search with flexible format matching
# - Severity filtering and grouping
# - ID parsing utilities
# - RMF/CCI cross-referencing
# - Optional HTTP caching (via faraday-http-cache)
# - Optional rate limiting (via limiter)
module CyberTrackrHelper
  class Client
    attr_reader :api_client, :documents_api, :cci_api, :rmf_controls_api, :scap_api, :cache_enabled, :rate_limiter

    # Initialize the helper client with optional optimizations
    #
    # @param config [Hash] Configuration options
    # @option config [String] :host API hostname (default: 'cyber.trackr.live')
    # @option config [String] :base_path API base path (default: '/api')
    # @option config [Boolean] :enable_cache Enable HTTP caching (default: false)
    # @option config [Object] :cache_store Cache store (default: in-memory)
    # @option config [Integer] :cache_ttl Cache TTL in seconds (default: 3600)
    # @option config [Integer] :rate_limit_per_second Max requests per second (default: nil)
    #
    # @example Basic usage
    #   client = CyberTrackrHelper::Client.new
    #
    # @example With caching and rate limiting
    #   client = CyberTrackrHelper::Client.new(
    #     enable_cache: true,
    #     cache_ttl: 3600,
    #     rate_limit_per_second: 10
    #   )
    def initialize(config = {})
      # Configure the client
      CyberTrackrClient.configure do |c|
        c.host = config[:host] || 'cyber.trackr.live'
        c.base_path = config[:base_path] || '/api'
        c.debugging = config[:debugging] || false
        c.timeout = config[:timeout] || 30
      end

      # Initialize API interfaces
      @api_client = CyberTrackrClient::ApiClient.default
      @documents_api = CyberTrackrClient::DocumentsApi.new(@api_client)
      @cci_api = CyberTrackrClient::CCIApi.new(@api_client)
      @rmf_controls_api = CyberTrackrClient::RMFControlsApi.new(@api_client)
      @scap_api = CyberTrackrClient::SCAPApi.new(@api_client)

      # Optional caching setup
      @cache_enabled = config[:enable_cache] || false
      if @cache_enabled && defined?(CyberTrackrHelper::CACHE_AVAILABLE)
        setup_caching(config)
      elsif @cache_enabled
        warn 'faraday-http-cache not installed. Install with: gem install faraday-http-cache'
        @cache_enabled = false
      end

      # Optional rate limiting setup
      @rate_limiter = (RateLimiter.custom(config[:rate_limit_per_second]) if config[:rate_limit_per_second] && defined?(CyberTrackrHelper::RATE_LIMIT_AVAILABLE))
    end

    # Fetch a complete STIG with all control details
    # @param name [String] STIG name
    # @param version [String] Version number
    # @param release [String] Release number
    # @param delay [Float] Delay between API calls in seconds (default: 0.1)
    # @yield [current, total, vuln_id] Progress callback
    # @return [Hash] Complete STIG with all control details
    def fetch_complete_stig(name, version, release, delay: 0.1)
      # Get the base document
      doc = @documents_api.get_document(name, version, release)

      # Convert to hash for easier manipulation
      result = doc.to_hash

      # Check if we have requirements to fetch
      return result if result[:requirements].nil? || result[:requirements].empty?

      total = result[:requirements].size

      # Fetch detailed data for each requirement
      index = 0
      result[:requirements].each_key do |vuln_id|
        # Progress callback
        yield(index + 1, total, vuln_id) if block_given?

        begin
          # Fetch detailed control data
          detailed = @documents_api.get_requirement(name, version, release, vuln_id)

          # Replace summary with detailed data
          result[:requirements][vuln_id] = detailed.to_hash

          # Rate limiting
          sleep delay if delay.positive? && index < total - 1
        rescue StandardError => e
          warn "Failed to fetch details for #{vuln_id}: #{e.message}"
        end

        index += 1
      end

      result
    end

    # List all STIGs (filters out SRGs)
    # @return [Hash] Hash of STIG names to version arrays
    def list_stigs
      all_docs = @documents_api.list_all_documents
      all_docs.reject { |name, _versions| is_srg?(name) }
    end

    # List all SRGs (filters out STIGs)
    # @return [Hash] Hash of SRG names to version arrays
    def list_srgs
      all_docs = @documents_api.list_all_documents
      all_docs.select { |name, _versions| is_srg?(name) }
    end

    # Check if a document name is an SRG
    # @param name [String] Document name
    # @return [Boolean] true if SRG, false if STIG
    def is_srg?(name)
      name_str = name.to_s
      name_str.include?('Security_Requirements_Guide') ||
        name_str.include?('(SRG)') ||
        name_str.end_with?('SRG')
    end

    # Search for documents by keyword
    # @param keyword [String] Search term
    # @param type [Symbol] :all, :stig, or :srg
    # @return [Hash] Matching documents
    def search_documents(keyword, type: :all)
      all_docs = @documents_api.list_all_documents

      # Filter by type if requested
      filtered = case type
                 when :stig
                   all_docs.reject { |name, _| is_srg?(name) }
                 when :srg
                   all_docs.select { |name, _| is_srg?(name) }
                 else
                   all_docs
                 end

      # Search by keyword
      filtered.select { |name, _| name.to_s.downcase.include?(keyword.downcase) }
    end

    # Get the latest version of a document
    # @param name [String] Document name
    # @return [Hash, nil] Latest version info or nil if not found
    def get_latest_version(name)
      all_docs = @documents_api.list_all_documents
      # Handle both string and symbol keys
      versions = all_docs[name] || all_docs[name.to_sym]

      return nil if versions.nil? || versions.empty?

      # Sort by version and release, return the latest
      # Handle both hash and object formats
      versions.max_by do |v|
        if v.respond_to?(:version)
          [v.version.to_i, v.release.to_f]
        else
          [v['version'].to_i, v['release'].to_f]
        end
      end
    end

    # Fetch all controls for a specific severity
    # @param name [String] STIG name
    # @param version [String] Version number
    # @param release [String] Release number
    # @param severity [String] Severity level (low, medium, high)
    # @return [Array<Hash>] Controls matching the severity
    def fetch_controls_by_severity(name, version, release, severity)
      doc = @documents_api.get_document(name, version, release)

      doc.requirements.values.select { |req| req.severity&.downcase == severity.downcase }
    end

    # Get CCIs for a specific RMF control
    # @param control [String] RMF control ID (e.g., "AC-1")
    # @param revision [Integer] RMF revision (4 or 5)
    # @return [Array<String>] CCI IDs that map to this control
    def get_ccis_for_rmf_control(control, revision = 5)
      # Get all CCIs
      all_ccis = @cci_api.list_ccis

      # Filter CCIs that reference this control
      matching_ccis = []

      all_ccis.each_key do |cci_id|
        # Get detailed CCI info to check RMF mapping

        detailed = @cci_api.get_cci_details(cci_id)

        # Check if this CCI maps to our control
        if detailed.assessment_procedures&.any? do |ap|
          ap['control_identifier']&.upcase == control.upcase &&
          ap['nist_control_family'] == "NIST-800-53-R#{revision}"
        end
          matching_ccis << cci_id
        end
      rescue StandardError => e
        warn "Error fetching CCI #{cci_id}: #{e.message}"
      end

      matching_ccis
    end

    # Batch download multiple STIGs
    # @param stig_list [Array<Hash>] Array of hashes with :name, :version, :release keys
    # @param output_dir [String] Directory to save files
    # @param delay [Float] Delay between downloads
    # @yield [index, total, name] Progress callback
    def batch_download_stigs(stig_list, output_dir, delay: 1.0)
      require 'fileutils'
      require 'json'

      FileUtils.mkdir_p(output_dir)

      stig_list.each_with_index do |stig_info, index|
        name = stig_info[:name]
        version = stig_info[:version]
        release = stig_info[:release]

        yield(index + 1, stig_list.size, name) if block_given?

        begin
          # Fetch complete STIG
          complete_stig = fetch_complete_stig(name, version, release) do |curr, total, vuln|
            puts "  Fetching control #{curr}/#{total}: #{vuln}"
          end

          # Save to file
          filename = "#{name}_v#{version}r#{release}.json"
          filepath = File.join(output_dir, filename)

          File.write(filepath, JSON.pretty_generate(complete_stig))
          puts "Saved: #{filepath}"

          # Rate limiting between STIGs
          sleep delay if delay.positive? && index < stig_list.size - 1
        rescue StandardError => e
          warn "Failed to download #{name}: #{e.message}"
        end
      end
    end

    # Generate a compliance summary for a STIG
    # @param name [String] STIG name
    # @param version [String] Version number
    # @param release [String] Release number
    # @return [Hash] Summary with counts by severity
    def generate_compliance_summary(name, version, release)
      doc = @documents_api.get_document(name, version, release)

      summary = {
        total: doc.requirements.size,
        by_severity: {
          high: 0,
          medium: 0,
          low: 0
        }
      }

      doc.requirements.each_value do |req|
        severity = req.severity&.downcase&.to_sym
        summary[:by_severity][severity] += 1 if summary[:by_severity].key?(severity)
      end

      summary
    end

    # ===== RMF Control Helpers =====

    # Get all controls for a specific family
    # @param family_code [String] RMF family code (e.g., 'AC', 'AU', 'CM')
    # @param revision [Integer] RMF revision (4 or 5, default: 5)
    # @return [Hash] Controls in the family
    def get_control_family(family_code, revision = 5)
      all_controls = revision == 4 ? @rmf_controls_api.list_rmf_controls_v4 : @rmf_controls_api.list_rmf_controls_v5

      all_controls.select { |control_id, _| control_id.to_s.start_with?("#{family_code.upcase}-") }
    end

    # Compare a control between Rev 4 and Rev 5
    # @param control_id [String] RMF control ID (e.g., 'AC-1')
    # @return [Hash] Comparison of rev 4 vs rev 5
    def compare_control_revisions(control_id)
      {
        control_id: control_id,
        rev4: @rmf_controls_api.get_rmf_control_v4(control_id).to_hash,
        rev5: @rmf_controls_api.get_rmf_control_v5(control_id).to_hash
      }
    rescue StandardError => e
      { control_id: control_id, error: e.message }
    end

    # Get control with all mapped CCIs
    # @param control_id [String] RMF control ID (e.g., 'AC-1')
    # @param revision [Integer] RMF revision (4 or 5, default: 5)
    # @return [Hash] Control details with CCIs
    def get_control_with_ccis(control_id, revision = 5)
      control = revision == 4 ? @rmf_controls_api.get_rmf_control_v4(control_id) : @rmf_controls_api.get_rmf_control_v5(control_id)

      {
        control: control.to_hash,
        ccis: get_ccis_for_rmf_control(control_id, revision)
      }
    end

    # ===== CCI Helpers =====

    # Search CCI definitions by keyword
    # @param keyword [String] Search term
    # @return [Hash] Matching CCIs with definitions
    def search_ccis(keyword)
      all_ccis = @cci_api.list_ccis

      all_ccis.select { |_cci_id, definition| definition.to_s.downcase.include?(keyword.downcase) }
    end

    # Get CCIs associated with a STIG requirement
    # @param name [String] STIG name
    # @param version [String] Version number
    # @param release [String] Release number
    # @param vuln_id [String] V-ID (e.g., 'V-214518')
    # @return [Array<String>] CCI IDs
    def get_ccis_for_stig_requirement(name, version, release, vuln_id)
      requirement = @documents_api.get_requirement(name, version, release, vuln_id)

      # Extract CCIs from requirement (they're usually in cci_control field or similar)
      ccis = []
      if requirement.respond_to?(:cci_control)
        ccis = Array(requirement.cci_control)
      elsif requirement.respond_to?(:to_hash)
        req_hash = requirement.to_hash
        ccis = Array(req_hash[:cci_control] || req_hash['cci_control'])
      end

      ccis.compact.uniq
    end

    # Get detailed CCI with mapped RMF controls
    # @param cci_id [String] CCI ID (e.g., 'CCI-000001')
    # @return [Hash] CCI details with RMF mappings
    def get_cci_with_controls(cci_id)
      cci = @cci_api.get_cci_details(cci_id).to_hash

      # Extract control identifiers from assessment procedures
      controls = {}
      cci[:assessment_procedures]&.each do |ap|
        control_id = ap['control_identifier'] || ap[:control_identifier]
        family = ap['nist_control_family'] || ap[:nist_control_family]
        next unless control_id && family

        revision = family =~ /R5/i ? 5 : 4
        controls[control_id] ||= { revisions: [] }
        controls[control_id][:revisions] << revision
      end

      { cci: cci, mapped_controls: controls }
    end

    # ===== SCAP Helpers =====

    # List SCAP documents for a specific STIG
    # @param stig_name [String] STIG name to search for
    # @return [Hash] Matching SCAP documents
    def list_scap_for_stig(stig_name)
      all_scap = @scap_api.list_scap_documents

      # SCAP documents often have STIG name embedded
      all_scap.select { |name, _| name.to_s.include?(stig_name) }
    end

    # Get latest SCAP document for a given STIG
    # @param stig_name [String] STIG name
    # @return [Hash, nil] Latest SCAP document info
    def get_latest_scap_for_stig(stig_name)
      scap_docs = list_scap_for_stig(stig_name)
      return nil if scap_docs.empty?

      # Get the first match and find its latest version
      scap_name = scap_docs.keys.first
      get_latest_version(scap_name)
    end

    # ===== Cross-Reference Helpers =====

    # Map STIG requirements to RMF controls via CCIs
    # @param name [String] STIG name
    # @param version [String] Version number
    # @param release [String] Release number
    # @param delay [Float] Delay between API calls
    # @return [Hash] Mapping of V-IDs to RMF controls
    def map_stig_to_rmf(name, version, release, delay: 0.1)
      doc = @documents_api.get_document(name, version, release)
      mapping = {}

      doc.requirements.each_key do |vuln_id|
        # Get CCIs for this requirement
        ccis = get_ccis_for_stig_requirement(name, version, release, vuln_id)

        # For each CCI, get mapped controls
        controls = []
        ccis.each do |cci_id|
          cci_details = get_cci_with_controls(cci_id)
          controls.concat(cci_details[:mapped_controls].keys)
        end

        mapping[vuln_id] = {
          ccis: ccis,
          rmf_controls: controls.uniq
        }

        sleep delay if delay.positive?
      rescue StandardError => e
        warn "Error mapping #{vuln_id}: #{e.message}"
        mapping[vuln_id] = { error: e.message }
      end

      mapping
    end

    # Get the full compliance chain for a requirement
    # @param name [String] STIG name
    # @param version [String] Version number
    # @param release [String] Release number
    # @param vuln_id [String] V-ID (e.g., 'V-214518')
    # @return [Hash] Complete chain: STIG req → CCI → RMF control
    def get_compliance_chain(name, version, release, vuln_id)
      requirement = @documents_api.get_requirement(name, version, release, vuln_id).to_hash
      ccis = get_ccis_for_stig_requirement(name, version, release, vuln_id)

      chain = {
        stig_requirement: {
          v_id: vuln_id,
          title: requirement[:rule_title],
          severity: requirement[:severity]
        },
        ccis: [],
        rmf_controls: []
      }

      ccis.each do |cci_id|
        cci_info = get_cci_with_controls(cci_id)
        chain[:ccis] << {
          id: cci_id,
          definition: cci_info[:cci][:definition]
        }
        chain[:rmf_controls].concat(cci_info[:mapped_controls].keys)
      end

      chain[:rmf_controls].uniq!
      chain
    end

    # Find all STIGs that implement a specific RMF control
    # Note: This is a slow operation as it requires searching through many STIGs
    # @param control_id [String] RMF control ID (e.g., 'AC-1')
    # @param revision [Integer] RMF revision (4 or 5)
    # @param stig_filter [String, nil] Optional STIG name filter to limit search
    # @return [Hash] STIGs and requirements that implement this control
    def find_stigs_for_control(control_id, revision = 5, stig_filter: nil)
      # First get CCIs for this control
      ccis = get_ccis_for_rmf_control(control_id, revision)

      results = {
        control_id: control_id,
        revision: revision,
        ccis: ccis,
        stigs: {}
      }

      # Get list of STIGs to search
      stigs_to_search = list_stigs
      stigs_to_search = stigs_to_search.select { |name, _| name.to_s.include?(stig_filter) } if stig_filter

      warn "Searching #{stigs_to_search.size} STIGs for control #{control_id} (this may take a while)..."

      stigs_to_search.each do |stig_name, _versions|
        # Get latest version
        latest = get_latest_version(stig_name)
        next unless latest

        version = latest.respond_to?(:version) ? latest.version : latest['version']
        release = latest.respond_to?(:release) ? latest.release : latest['release']

        # Check this STIG for matching requirements
        begin
          doc = @documents_api.get_document(stig_name, version, release)

          matching_reqs = doc.requirements.select do |_vuln_id, req|
            req_ccis = Array(req.cci_control || req['cci_control'])
            req_ccis.intersect?(ccis)
          end

          results[:stigs][stig_name] = matching_reqs unless matching_reqs.empty?
        rescue StandardError => e
          warn "Error checking STIG #{stig_name}: #{e.message}"
        end
      end

      results
    end

    # ===== Severity Filtering Helpers (Python Parity) =====

    # Get requirements filtered by severity level(s)
    # @param name [String] STIG name
    # @param version [String] Version number
    # @param release [String] Release number
    # @param severities [Array<String>] Severity levels to include (default: ['high'])
    # @return [Hash] Filtered requirements
    def get_requirements_by_severity(name, version, release, severities: ['high'])
      doc = @documents_api.get_document(name, version, release)
      requirements = doc.requirements || {}

      requirements.select do |_v_id, req|
        severities.map(&:downcase).include?(req.severity&.downcase)
      end
    end

    # Convenience method to get only HIGH severity requirements
    # @param name [String] STIG name
    # @param version [String] Version number
    # @param release [String] Release number
    # @return [Hash] High severity requirements only
    def get_high_severity_requirements(name, version, release)
      get_requirements_by_severity(name, version, release, severities: ['high'])
    end

    # Get summary of requirements grouped by severity
    # @param name [String] STIG name
    # @param version [String] Version number
    # @param release [String] Release number
    # @return [Hash] Hash with severity levels as keys, arrays of V-IDs as values
    def get_requirements_summary_by_severity(name, version, release)
      doc = @documents_api.get_document(name, version, release)
      requirements = doc.requirements || {}

      summary = { 'high' => [], 'medium' => [], 'low' => [] }

      requirements.each do |v_id, req|
        severity = req.severity&.downcase
        summary[severity] << v_id if summary.key?(severity)
      end

      summary
    end

    # Get comprehensive information about a control family
    # @param family_code [String] Two-letter family code (e.g., 'AC')
    # @param revision [Integer] RMF revision (4 or 5, default: 5)
    # @return [Hash] Family information with full name and controls
    def get_control_family_info(family_code, revision = 5)
      {
        family_code: family_code.upcase,
        family_name: get_control_family_name(family_code),
        revision: revision,
        control_count: get_control_family(family_code, revision).size,
        controls: get_control_family(family_code, revision)
      }
    end

    # ===== Utilities Module (Python Parity) =====

    # Parse V-ID and extract numeric portion
    # @param v_id [String] V-ID in format V-XXXXXX
    # @return [Integer, nil] Numeric portion or nil if invalid
    def parse_v_id(v_id)
      match = v_id.match(/^V-(\d{6})$/)
      match ? match[1].to_i : nil
    end

    # Parse SV-ID into components
    # @param sv_id [String] SV-ID in format SV-NNNNNNrRRRRRR_rule
    # @return [Hash, nil] Hash with number, revision, type or nil
    def parse_sv_id(sv_id)
      match = sv_id.match(/^SV-(\d+)r(\d+)_(\w+)$/)
      return nil unless match

      {
        number: match[1].to_i,
        revision: match[2].to_i,
        type: match[3]
      }
    end

    # Parse SRG-ID into components
    # @param srg_id [String] SRG-ID in format SRG-CAT-NNNNN-SUBCAT-NNNNN
    # @return [Hash, nil] Hash with category, number, subcategory, subnumber
    def parse_srg_id(srg_id)
      match = srg_id.match(/^SRG-([A-Z]+)-(\d+)-([A-Z]+)-(\d+)$/)
      return nil unless match

      {
        category: match[1],
        number: match[2].to_i,
        subcategory: match[3],
        subnumber: match[4].to_i
      }
    end

    # Parse CCI-ID and extract numeric portion
    # @param cci_id [String] CCI-ID in format CCI-XXXXXX
    # @return [Integer, nil] Numeric portion or nil if invalid
    def parse_cci_id(cci_id)
      match = cci_id.match(/^CCI-(\d{6})$/)
      match ? match[1].to_i : nil
    end

    # Parse RMF control ID into components
    # @param control_id [String] RMF control in format XX-N or XX-N (N)
    # @return [Hash, nil] Hash with family, number, enhancement
    def parse_rmf_control(control_id)
      match = control_id.match(/^([A-Z]+)-(\d+)(?:\s*\((\d+)\))?$/)
      return nil unless match

      {
        family: match[1],
        number: match[2].to_i,
        enhancement: match[3]&.to_i
      }
    end

    # Get full name for RMF control family code
    # @param family_code [String] Two-letter family code
    # @return [String] Full family name
    def get_control_family_name(family_code)
      family_names = {
        'AC' => 'Access Control',
        'AT' => 'Awareness and Training',
        'AU' => 'Audit and Accountability',
        'CA' => 'Assessment, Authorization, and Monitoring',
        'CM' => 'Configuration Management',
        'CP' => 'Contingency Planning',
        'IA' => 'Identification and Authentication',
        'IR' => 'Incident Response',
        'MA' => 'Maintenance',
        'MP' => 'Media Protection',
        'PE' => 'Physical and Environmental Protection',
        'PL' => 'Planning',
        'PM' => 'Program Management',
        'PS' => 'Personnel Security',
        'PT' => 'Personally Identifiable Information Processing and Transparency',
        'RA' => 'Risk Assessment',
        'SA' => 'System and Services Acquisition',
        'SC' => 'System and Communications Protection',
        'SI' => 'System and Information Integrity',
        'SR' => 'Supply Chain Risk Management'
      }

      family_names[family_code.upcase] || "Unknown Family (#{family_code})"
    end
  end
end

# Example usage:
if __FILE__ == $PROGRAM_NAME
  client = CyberTrackrHelper::Client.new

  # List all STIGs
  stigs = client.list_stigs
  puts "Found #{stigs.size} STIGs"

  # Search for Juniper STIGs
  juniper_stigs = client.search_documents('juniper', type: :stig)
  puts "\nJuniper STIGs:"
  juniper_stigs.each_key do |name|
    latest = client.get_latest_version(name)
    puts "  #{name}: v#{latest['version']}r#{latest['release']}"
  end

  # Fetch a complete STIG with progress
  puts "\nFetching complete STIG..."
  complete = client.fetch_complete_stig('Juniper_SRX_Services_Gateway_ALG', '3', '3') do |curr, total, vuln|
    puts "Progress: #{curr}/#{total} - #{vuln}"
  end

  puts "Fetched #{complete[:requirements].size} complete controls"
end
