# Test and monitor AL code

## Lab 5.1 · A test that proves nothing

**Goal.** A test that fails against the starter of lab 3.1 and passes once that lab is fixed.

**Starter.**

```al
codeunit 50150 "LRN Tier Tests"
{
    Subtype = Test;

    [Test]
    procedure EmptyTierIsEmpty()
    var
        Tier: Record "LRN Tier";
        TierCheck: Codeunit "LRN Tier Check";
    begin
        Tier."Code" := 'T1';
        Tier.Insert();
        TierCheck.IsEmpty('T1');
    end;
}
```

**Hint.** Change the code under test so it returns the wrong answer and ask whether this test notices.

**Proof.** Add a second test with one customer in the tier. Say which of the two tests is red before the fix and why. Without a server, report both as written and not run.

## Lab 5.2 · Finding your own event

**Goal.** A query that counts this event per tier in the publisher's Application Insights resource.

**Starter.**

```al
codeunit 50151 "LRN Trace"
{
    procedure TierMissing()
    var
        Dimensions: Dictionary of [Text, Text];
    begin
        Dimensions.Add('tier', 'NONE');
        Session.LogMessage('LRN0001', 'Tier missing', Verbosity::Warning,
            DataClassification::SystemMetadata, TelemetryScope::ExtensionPublisher, Dimensions);
    end;
}
```

**Hint.** The event ID and the dimension key do not arrive with the names written in the code.

**Proof.** Change the scope to `TelemetryScope::All` and say which resources receive the event now. Then say what must never be put in a dimension.
