# GreenBite — Prototype Test Plan

The following are planned manual acceptance tests. Mark a test as passed only after running it in the target environment and recording evidence.

| ID | Test | Expected result |
|---|---|---|
| T01 | Open the home page | Landing page loads and sample available listings are visible |
| T02 | Sign in with donor demo account | Donor dashboard opens |
| T03 | Create a donation with valid fields | New listing is stored and appears in donor inventory |
| T04 | Submit donation with missing required fields | Form validation prevents invalid submission |
| T05 | Sign in as NGO | NGO dashboard displays available listings |
| T06 | Request an available donation | Request is created and visible to the donor |
| T07 | NGO requests same donation twice | Duplicate request is prevented |
| T08 | Donor accepts a pending request | Request becomes Accepted and donation becomes Requested |
| T09 | Donor marks donation Picked Up, then Completed | Status changes are saved and visible |
| T10 | NGO tries to access donor-only action | Access is denied |
| T11 | Admin opens overview and user directory | Summary metrics and user rows load |
| T12 | Open /health | JSON health response reports application and database labels |

## Evidence collection
For each executed test, record date, browser, account role, result (Pass/Fail), and a screenshot. This document is a test plan, not a claim that these tests have already passed.
