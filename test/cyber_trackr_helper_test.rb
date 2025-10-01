# frozen_string_literal: true

require_relative 'test_helper'
require 'webmock/minitest' # WebMock for mocking HTTP requests in helper tests
require 'cyber_trackr_helper'

class HelperTest < Minitest::Test
  include TestHelper

  def setup
    @client = CyberTrackrHelper::Client.new
  end

  def test_stig_srg_detection
    # SRGs should be detected
    assert @client.is_srg?('Application_Security_Requirements_Guide')
    assert @client.is_srg?('Some_Technology_(SRG)')
    assert @client.is_srg?('Network_SRG')

    # STIGs should not be detected as SRGs
    refute @client.is_srg?('Juniper_SRX_Services_Gateway_ALG')
    refute @client.is_srg?('Windows_10')
    refute @client.is_srg?('RHEL_9_STIG')
  end

  def test_list_filtering
    mock_documents_list

    # Test STIG filtering
    stigs = @client.list_stigs
    assert_equal 2, stigs.size
    assert stigs.key?(:Juniper_SRX_Services_Gateway_ALG)
    assert stigs.key?(:Windows_10)

    # Test SRG filtering
    srgs = @client.list_srgs
    assert_equal 2, srgs.size
    assert srgs.key?(:Application_Security_Requirements_Guide)
    assert srgs.key?(:Network_Security_Requirements_Guide)
  end

  def test_document_search
    mock_documents_list

    # Case-insensitive search
    results = @client.search_documents('JUNIPER')
    assert_equal 1, results.size
    assert results.key?(:Juniper_SRX_Services_Gateway_ALG)

    # Search with type filter
    results = @client.search_documents('security', type: :srg)
    assert_equal 2, results.size  # Both SRGs have "Security" in name

    results = @client.search_documents('security', type: :stig)
    assert_equal 0, results.size  # No STIGs have "Security" in name
  end

  def test_latest_version_selection
    mock_documents_list

    # Document with multiple versions
    latest = @client.get_latest_version('Juniper_SRX_Services_Gateway_ALG')
    assert_equal '3', latest.version
    assert_equal '3', latest.release

    # Non-existent document
    assert_nil @client.get_latest_version('NonExistent')
  end

  def test_fetch_complete_stig_with_progress
    title = 'Juniper_SRX_Services_Gateway_ALG'
    version = '3'
    release = '3'

    # Mock the initial document fetch
    mock_document(title, version, release, sample_document_detail(num_requirements: 3))

    # Mock individual requirement fetches
    mock_requirement(title, version, release, 'V-214518')
    mock_requirement(title, version, release, 'V-214519')
    mock_requirement(title, version, release, 'V-214520')

    # Track progress
    progress_updates = []

    result = @client.fetch_complete_stig(title, version, release, delay: 0) do |current, total, vuln_id|
      progress_updates << { current: current, total: total, vuln_id: vuln_id }
    end

    # Verify we got complete data
    assert_equal 3, result[:requirements].size
    assert result[:requirements]['V-214518'][:'check-text']
    assert result[:requirements]['V-214518'][:'fix-text']

    # Verify progress callbacks
    assert_equal 3, progress_updates.size
    assert_equal 1, progress_updates[0][:current]
    assert_equal 3, progress_updates[0][:total]
    assert_equal 'V-214518', progress_updates[0][:vuln_id]
  end

  def test_compliance_summary_generation
    title = 'Test_STIG'
    version = '1'
    release = '1'

    # Create a document with known severity distribution
    doc = sample_document_detail
    doc['requirements'] = {
      'V-1' => { 'title' => 'High 1', 'severity' => 'high', 'rule' => 'SV-1r1_rule', 'link' => '/stig/Test_STIG/1/1/V-1' },
      'V-2' => { 'title' => 'High 2', 'severity' => 'high', 'rule' => 'SV-2r1_rule', 'link' => '/stig/Test_STIG/1/1/V-2' },
      'V-3' => { 'title' => 'Medium 1', 'severity' => 'medium', 'rule' => 'SV-3r1_rule', 'link' => '/stig/Test_STIG/1/1/V-3' },
      'V-4' => { 'title' => 'Medium 2', 'severity' => 'medium', 'rule' => 'SV-4r1_rule', 'link' => '/stig/Test_STIG/1/1/V-4' },
      'V-5' => { 'title' => 'Medium 3', 'severity' => 'medium', 'rule' => 'SV-5r1_rule', 'link' => '/stig/Test_STIG/1/1/V-5' },
      'V-6' => { 'title' => 'Low 1', 'severity' => 'low', 'rule' => 'SV-6r1_rule', 'link' => '/stig/Test_STIG/1/1/V-6' }
    }

    mock_document(title, version, release, doc)

    summary = @client.generate_compliance_summary(title, version, release)

    assert_equal 6, summary[:total]
    assert_equal 2, summary[:by_severity][:high]
    assert_equal 3, summary[:by_severity][:medium]
    assert_equal 1, summary[:by_severity][:low]
  end

  def test_controls_by_severity_filtering
    title = 'Test_STIG'
    version = '1'
    release = '1'

    # Create mixed severity controls
    doc = sample_document_detail
    doc['requirements'] = {
      'V-1' => { 'title' => 'High 1', 'severity' => 'high', 'rule' => 'SV-1r1_rule', 'link' => '/stig/Test_STIG/1/1/V-1' },
      'V-2' => { 'title' => 'Medium 1', 'severity' => 'medium', 'rule' => 'SV-2r1_rule', 'link' => '/stig/Test_STIG/1/1/V-2' },
      'V-3' => { 'title' => 'High 2', 'severity' => 'high', 'rule' => 'SV-3r1_rule', 'link' => '/stig/Test_STIG/1/1/V-3' },
      'V-4' => { 'title' => 'Low 1', 'severity' => 'low', 'rule' => 'SV-4r1_rule', 'link' => '/stig/Test_STIG/1/1/V-4' }
    }

    mock_document(title, version, release, doc)

    # Filter high severity
    high_controls = @client.fetch_controls_by_severity(title, version, release, 'high')
    assert_equal 2, high_controls.size
    assert_equal 'High 1', high_controls[0].title
    assert_equal 'High 2', high_controls[1].title

    # Filter medium severity (case insensitive)
    medium_controls = @client.fetch_controls_by_severity(title, version, release, 'MEDIUM')
    assert_equal 1, medium_controls.size
    assert_equal 'Medium 1', medium_controls[0].title
  end

  # ===== Tests for Python Parity Features =====

  def test_get_requirements_by_severity
    mock_document('Test_STIG', '1', '1', {
      'id' => 'Test_STIG',
      'title' => 'Test',
      'description' => 'Test',
      'status' => 'accepted',
      'published' => '2024-01-01',
      'requirements' => {
        'V-1' => { 'severity' => 'high', 'title' => 'High 1', 'rule' => 'SV-1r1_rule', 'link' => '/test' },
        'V-2' => { 'severity' => 'medium', 'title' => 'Med 1', 'rule' => 'SV-2r1_rule', 'link' => '/test' },
        'V-3' => { 'severity' => 'high', 'title' => 'High 2', 'rule' => 'SV-3r1_rule', 'link' => '/test' }
      }
    })

    high = @client.get_requirements_by_severity('Test_STIG', '1', '1', severities: ['high'])
    assert_equal 2, high.size

    high_med = @client.get_requirements_by_severity('Test_STIG', '1', '1', severities: ['high', 'medium'])
    assert_equal 3, high_med.size
  end

  def test_get_high_severity_requirements
    mock_document('Test_STIG', '1', '1', {
      'id' => 'Test_STIG',
      'title' => 'Test',
      'description' => 'Test',
      'status' => 'accepted',
      'published' => '2024-01-01',
      'requirements' => {
        'V-1' => { 'severity' => 'high', 'title' => 'High 1', 'rule' => 'SV-1r1_rule', 'link' => '/test' },
        'V-2' => { 'severity' => 'medium', 'title' => 'Med 1', 'rule' => 'SV-2r1_rule', 'link' => '/test' }
      }
    })

    high_only = @client.get_high_severity_requirements('Test_STIG', '1', '1')
    assert_equal 1, high_only.size
    assert high_only.key?('V-1')
  end

  def test_get_requirements_summary_by_severity
    mock_document('Test_STIG', '1', '1', {
      'id' => 'Test_STIG',
      'title' => 'Test',
      'description' => 'Test',
      'status' => 'accepted',
      'published' => '2024-01-01',
      'requirements' => {
        'V-1' => { 'severity' => 'high', 'title' => 'High 1', 'rule' => 'SV-1r1_rule', 'link' => '/test' },
        'V-2' => { 'severity' => 'high', 'title' => 'High 2', 'rule' => 'SV-2r1_rule', 'link' => '/test' },
        'V-3' => { 'severity' => 'medium', 'title' => 'Med 1', 'rule' => 'SV-3r1_rule', 'link' => '/test' },
        'V-4' => { 'severity' => 'low', 'title' => 'Low 1', 'rule' => 'SV-4r1_rule', 'link' => '/test' }
      }
    })

    summary = @client.get_requirements_summary_by_severity('Test_STIG', '1', '1')
    assert_equal 2, summary['high'].size
    assert_equal 1, summary['medium'].size
    assert_equal 1, summary['low'].size
  end

  def test_id_parsing
    # V-ID parsing
    assert_equal 214518, @client.parse_v_id('V-214518')
    assert_equal 1, @client.parse_v_id('V-000001')
    assert_nil @client.parse_v_id('invalid')

    # SV-ID parsing
    sv = @client.parse_sv_id('SV-214518r997541_rule')
    assert_equal 214518, sv[:number]
    assert_equal 997541, sv[:revision]
    assert_equal 'rule', sv[:type]
    assert_nil @client.parse_sv_id('invalid')

    # CCI-ID parsing
    assert_equal 213, @client.parse_cci_id('CCI-000213')
    assert_nil @client.parse_cci_id('invalid')

    # RMF control parsing
    rmf = @client.parse_rmf_control('AC-1')
    assert_equal 'AC', rmf[:family]
    assert_equal 1, rmf[:number]
    assert_nil rmf[:enhancement]

    rmf_enhanced = @client.parse_rmf_control('AC-2 (1)')
    assert_equal 'AC', rmf_enhanced[:family]
    assert_equal 2, rmf_enhanced[:number]
    assert_equal 1, rmf_enhanced[:enhancement]
  end

  def test_control_family_name
    assert_equal 'Access Control', @client.get_control_family_name('AC')
    assert_equal 'Audit and Accountability', @client.get_control_family_name('AU')
    assert_equal 'Access Control', @client.get_control_family_name('ac') # Case insensitive
    assert_match /Unknown Family/, @client.get_control_family_name('XX')
  end

  def test_smart_search_normalization
    mock_documents_list

    # All these should find the same results due to normalization
    result1 = @client.search_documents('juniper')
    result2 = @client.search_documents('Juniper')
    result3 = @client.search_documents('JUNIPER')

    assert_equal result1.size, result2.size
    assert_equal result2.size, result3.size

    # Test flexible format matching (spaces, underscores, hyphens)
    # Would need to add a document with these patterns to test properly
    # For now, just verify the search doesn't crash
    assert @client.search_documents('Red Hat').is_a?(Hash)
    assert @client.search_documents('RedHat').is_a?(Hash)
    assert @client.search_documents('red_hat').is_a?(Hash)
  end
end
