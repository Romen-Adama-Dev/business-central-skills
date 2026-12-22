# A read-only API contract · runtime 16

Use a dedicated [API page](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-api-pagetype). Keep the publisher, group, version, entity set and key stable. Expose only necessary fields and check permissions for the consuming identity. API pages cannot be extended. A compatible endpoint can list several APIVersion values. Give breaking changes a separate page and version, and test the old contract before retiring it.

```al
page 50122 "LAB Customer API"
{
    PageType = API;
    SourceTable = Customer;
    APIPublisher = 'lab';
    APIGroup = 'directory';
    APIVersion = 'v1.0';
    EntityName = 'customerEntry';
    EntitySetName = 'customerEntries';
    ODataKeyFields = SystemId;
    InsertAllowed = false;
    ModifyAllowed = false;
    DeleteAllowed = false;
    layout
    {
        area(Content)
        {
            repeater(Entries)
            {
                field(id; Rec.SystemId) { Caption = 'Id'; }
                field(number; Rec."No.") { Caption = 'Number'; }
            }
        }
    }
}
```

For a mock client use the relative path `api/lab/directory/v1.0/companies({companyId})/customerEntries`. Test a key lookup, a denied write and two pages with a repeated identifier. Follow the returned next link within the trusted origin. If page two times out, label totals partial and resume once before stopping. Check [online OData limits](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/administration/operational-limits-online) for concurrency, throttling and timeouts at deployment. Back off on 429 and 503. Reconcile write outcomes before retrying.
