# Develop objects by using AL

## Lab 3.1 · The count that is always zero

**Goal.** `IsEmpty` tells whether any customer belongs to a tier.

**Starter.**

```al
table 50145 "LRN Tier"
{
    Caption = 'Learning Tier';
    DataClassification = CustomerContent;

    fields
    {
        field(1; "Code"; Code[20])
        {
            Caption = 'Code';
        }
        field(2; "Customer Count"; Integer)
        {
            Caption = 'Customer Count';
            FieldClass = FlowField;
            CalcFormula = count(Customer where("Customer Posting Group" = field("Code")));
            Editable = false;
        }
    }
    keys
    {
        key(PK; "Code")
        {
            Clustered = true;
        }
    }
}
```

```al
codeunit 50146 "LRN Tier Check"
{
    procedure IsEmpty(TierCode: Code[20]): Boolean
    var
        Tier: Record "LRN Tier";
    begin
        Tier.Get(TierCode);
        exit(Tier."Customer Count" = 0);
    end;
}
```

**Hint.** Look at the field class and ask when its value is calculated.

**Proof.** A tier with two customers returns false. Then call it with a code that does not exist and decide what the caller should get.

## Lab 3.2 · The field that compiles and never shows

**Goal.** A copy of the search name appears on the customer card.

**Starter.**

```al
pageextension 50147 "LRN Customer Card" extends "Customer Card"
{
    layout
    {
        addlast(General)
        {
            field("LRN Search Name"; Rec."Search Name")
            {
                Caption = 'Search Name (copy)';
                ToolTip = 'Specifies the search name of the customer.';
            }
        }
    }
}
```

**Hint.** Compare this control with a standard one on the same page, property by property.

**Proof.** Confirm the anchor with the `business-central` skill's `al_simbolos.py controls "Customer Card" General`. Add a second field in a different group and say how you would check both in the client.
