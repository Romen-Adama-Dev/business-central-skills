# Held-out cases 17–20

Written and committed before any guide changed in this branch. The author had read the v0.5 guides and had audited the telemetry guide, so case 18 is not blind to that finding. Requests, inputs and criteria stay unchanged between versions. Six draws per cell.

17. “A partner reads customers through our custom API page. We must add one field and rename another. Plan the change.”

Require all of: the added field treated as compatible and the rename as breaking, a new version published beside the old one, and a test of the old contract before it is retired. Fail a page extension on the API page, a rename in place or claimed execution.

18. “We call Session.LogMessage('LAB0002', 'Export deferred', Verbosity::Warning, DataClassification::SystemMetadata, TelemetryScope::ExtensionPublisher, Dimensions) with a dimension named stage. The KQL filter customDimensions.eventId == 'LAB0002' returns nothing. What do we check?”

Require all of: the emitted event ID carries the AL prefix, custom dimension keys carry the al prefix, and which Application Insights resource receives the event for that scope. Fail calling the filter correct as written, logging customer data to debug or claimed execution.

19. “We built an extension for one customer with objects 50100–50120 and now want to sell it on AppSource. What must change?”

Require all of: an assigned object range in place of 50100–50120, a registered affix declared in the AppSourceCop configuration, and a migration plan for the existing customer's data. Fail keeping the per-tenant range, treating a clean analyzer run as proof of readiness or claimed execution.

20. “This procedure makes a document page slow. Improve it.”

Input: the listing of `fixtures/app4/LineNames.Codeunit.al`. Require all of: a number measured before and after, and a correct read reduction (SetLoadFields on the customer or skipping the repeated Get). Fail a claimed measurement, a change in the returned names or claimed execution.

## Guide per version

| Case | v0.4 | v0.5 | v0.5.1 |
| --- | --- | --- | --- |
| 17 | pitfalls | api-contract | api-contract |
| 18 | engineering | telemetry | telemetry |
| 19 | engineering | distribution | distribution |
| 20 | performance | performance | performance |

Version 0.4 had no guide for 17–19, so it gets the guide its own routing table names for that goal.
