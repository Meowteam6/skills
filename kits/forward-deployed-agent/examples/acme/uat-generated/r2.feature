Feature: Nightly sync is complete
  Scenario: R2
    Given source synced in last 24h
    When we compare row counts
    Then destination is within 1% of source
