Feature: Admin can sign in with SSO
  Scenario: R1
    Given tenant exists
    When admin signs in through the IdP
    Then they land on the dashboard as admin
