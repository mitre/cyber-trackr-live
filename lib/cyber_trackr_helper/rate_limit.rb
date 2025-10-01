# frozen_string_literal: true

# Rate limiting utilities for cyber-trackr-live Ruby client
#
# Implements respectful rate limiting to avoid overwhelming the API

begin
  require 'ruby-limiter'
  RATE_LIMIT_AVAILABLE = true
rescue LoadError
  RATE_LIMIT_AVAILABLE = false
end

module CyberTrackrHelper
  # Rate limiting configuration and utilities using ruby-limiter gem
  class RateLimiter
    # Create a rate limiter for batch operations (5 per second)
    # @return [Limiter::RateQueue] Configured rate limiter
    def self.for_batch_operation
      return nil unless RATE_LIMIT_AVAILABLE

      Limiter::RateQueue.new(5, interval: 1) # 5 calls per 1 second
    end

    # Create a rate limiter for single requests (10 per second)
    # @return [Limiter::RateQueue] Configured rate limiter
    def self.for_single_request
      return nil unless RATE_LIMIT_AVAILABLE

      Limiter::RateQueue.new(10, interval: 1) # 10 calls per 1 second
    end

    # Create a rate limiter for read operations (20 per second)
    # @return [Limiter::RateQueue] Configured rate limiter
    def self.for_read_operation
      return nil unless RATE_LIMIT_AVAILABLE

      Limiter::RateQueue.new(20, interval: 1) # 20 calls per 1 second
    end

    # Create custom rate limiter
    # @param calls_per_second [Integer] Number of calls per second
    # @return [Limiter::RateQueue] Configured rate limiter
    def self.custom(calls_per_second)
      return nil unless RATE_LIMIT_AVAILABLE

      Limiter::RateQueue.new(calls_per_second, interval: 1)
    end
  end
end
