# Integrate Business Central with other applications

## Lab 6.1 · Renaming a field a partner already reads

**Goal.** The partner gets `tierCode` and the customer count without the existing client breaking.

**Starter.**

```al
page 50152 "LRN Tier API"
{
    PageType = API;
    SourceTable = "LRN Tier";
    APIPublisher = 'lrn';
    APIGroup = 'learning';
    APIVersion = 'v1.0';
    EntityName = 'tier';
    EntitySetName = 'tiers';
    ODataKeyFields = SystemId;
    DelayedInsert = true;

    layout
    {
        area(Content)
        {
            repeater(Rows)
            {
                field(id; Rec.SystemId)
                {
                    Caption = 'Id';
                    Editable = false;
                }
                field(code; Rec."Code")
                {
                    Caption = 'Code';
                }
            }
        }
    }
}
```

**Hint.** Sort the two requests into the one an old client would not notice and the one that breaks it.

**Proof.** The v1.0 address still returns `code`. Say where the new field lives, when v1.0 can be retired and why a page extension is not an option here.

## Lab 6.2 · A key in the address

**Goal.** The call sends the key safely and reports failure as failure.

**Starter.**

```al
codeunit 50153 "LRN Rate Client"
{
    procedure Ping(ApiKey: Text): Boolean
    var
        Client: HttpClient;
        Response: HttpResponseMessage;
    begin
        exit(Client.Get('https://rates.example.invalid/ping?key=' + ApiKey, Response));
    end;
}
```

**Hint.** List every place the full address can end up being written. Then ask what `Get` returns when the server answers 401.

**Proof.** A 401 answer returns false and the key appears in no address, log or error text. Name the type that keeps the key out of the debugger.
