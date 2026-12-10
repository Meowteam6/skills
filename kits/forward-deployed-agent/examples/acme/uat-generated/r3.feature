Feature: Tenant is active
  Scenario: R3
    Given tenant created
    When we read tenant status
    Then status is active
