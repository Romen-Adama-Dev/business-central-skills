# Choose an AL design by the failure it prevents

Start with one use case, its invariant and the entry points that can change it. Before showing code, compare a setup-driven procedure with an interface. State when the simpler option wins. Introduce abstraction when a second behavior or a test seam justifies it.

| Situation | Design | Trade-off and verification |
| --- | --- | --- |
| A rule must hold in UI, API and background work | Shared domain codeunit with validation at the relevant write boundary | Direct assignment can bypass field validation. Trace Validate, Insert and Modify on all paths. |
| Two carriers compute rates differently | Strategy via an AL interface and implementations, optionally selected by an enum | Check runtime support. Test each implementation against the same examples and handle missing setup explicitly. |
| A provider changes its JSON contract | Adapter maps transport fields to stable domain values | Keep HttpClient and serialization outside posting logic. Exercise missing fields, new enum values and malformed dates. |
| Several callers need the same workflow | Facade codeunit with a narrow public procedure | Validate permissions and state in the workflow. Avoid letting callers bypass checks through a second public entry point. |
| An existing posting operation must trigger follow-up | Subscriber plus transactional outbox | Verify publisher timing, preview, rollback and duplicate delivery with [transactions](transactions.md). Avoid depending on subscriber order. |
| Report needs totals across many rows | Query or appropriate aggregates, optionally a temporary buffer | Measure reads and elapsed time. Check row counts, grouping and filters against a small reference set. |

## Worked choice: two shipping providers

A page action and a queued job both request a quote. Put the choice of carrier behind a small procedure. Let an interface express what is variable. Save the interface in `DemoRateProvider.Interface.al` and the implementation in `DemoFlatRate.Codeunit.al` on a supported runtime.

```al
interface "Demo Rate Provider"
{
    procedure Quote(WeightKg: Decimal): Decimal;
}
```

```al
codeunit 50101 "Demo Flat Rate" implements "Demo Rate Provider"
{
    procedure Quote(WeightKg: Decimal): Decimal
    begin
        if WeightKg <= 0 then
            Error(InvalidWeightErr);
        exit(5);
    end;

    var
        InvalidWeightErr: Label 'Weight must be positive.';
}
```

Use a free ID. The constant price is a teaching fixture in a single currency. Before production define units, currency, rounding, validity and how unavailable quotes differ from a zero price. Keep the provider call outside the posting transaction. For a single fixed formula a local procedure can be enough.

**Contract tests.** Both UI and background callers should receive the same quote for identical inputs. Reject zero and negative weight. A provider timeout must leave the document unchanged. A missing provider must produce a recoverable setup error. Check that the selected implementation cannot bypass company-specific configuration.

[Microsoft Learn · Interfaces in AL](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-interfaces-in-al)

For a design request, give a decision first, without implementation code. Contrast a simple procedure with an interface and test missing setup before expanding the chosen option.
