# Trace a failed operation · runtime 16

Separate [platform update events](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/administration/telemetry-extension-update-trace) from deliberate [extension telemetry](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-instrument-application-for-telemetry). Before querying, check which Application Insights resource is configured and who may read it. Give one stable event ID to each event meaning. This [LogMessage](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/methods-auto/session/session-logmessage-string-string-verbosity-dataclassification-telemetryscope-dictionary%5Btext,text%5D-method) example sends only a fixed stage and outcome. Never send order numbers, URLs, credentials or raw exception text.

```al
codeunit 50123 "LAB Export Trace"
{
    procedure RecordDeferred()
    var
        Dimensions: Dictionary of [Text, Text];
    begin
        Dimensions.Add('stage', 'export');
        Session.LogMessage('LAB0001', 'Export deferred', Verbosity::Warning,
            DataClassification::SystemMetadata, TelemetryScope::ExtensionPublisher, Dimensions);
    end;
}
```

Business Central [prefixes custom events](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-instrument-application-for-telemetry-app-insights): the event ID arrives as `ALLAB0001` and the dimension key as `alstage`. In an authorized publisher resource, use this read-only [KQL query](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/administration/telemetry-analyze-with-kql). Verify the event ID and time range before attributing a spike to a release.

```kusto
traces
| where timestamp > ago(24h)
| where tostring(customDimensions.eventId) == "ALLAB0001"
| summarize deferrals=count() by bin(timestamp, 1h)
| order by timestamp asc
```

No results can also mean wrong scope, delay or missing configuration. A compiled call does not demonstrate ingestion.
