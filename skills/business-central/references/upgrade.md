# Replace a published field without losing data

A shipment note stored the carrier as free text. Version 2 stores a code. The old field stays, marked obsolete, and an upgrade codeunit moves the data once per company.

Save the three objects as `DemoShipmentNote.Table.al`, `DemoCarrierUpgrade.Codeunit.al` and `DemoCarrierInstall.Codeunit.al`. Use free IDs.

```al
table 50110 "Demo Shipment Note"
{
    DataClassification = CustomerContent;

    fields
    {
        field(1; "Entry No."; Integer) { }
        field(2; "Carrier Name"; Text[50])
        {
            ObsoleteState = Pending;
            ObsoleteReason = 'Replaced by Carrier Code.';
            ObsoleteTag = '2.0';
        }
        field(3; "Carrier Code"; Code[20]) { }
    }

    keys
    {
        key(PK; "Entry No.") { Clustered = true; }
    }
}
```

```al
codeunit 50111 "Demo Carrier Upgrade"
{
    Subtype = Upgrade;

    trigger OnUpgradePerCompany()
    var
        UpgradeTag: Codeunit "Upgrade Tag";
    begin
        if UpgradeTag.HasUpgradeTag(CarrierCodeTag()) then
            exit;
        MoveCarrier();
        UpgradeTag.SetUpgradeTag(CarrierCodeTag());
    end;

    local procedure MoveCarrier()
    var
        Note: Record "Demo Shipment Note";
        TooLongErr: Label 'Map long carrier names before upgrading.';
    begin
        Note.SetFilter("Carrier Name", '<>%1', '');
        if Note.FindSet(true) then
            repeat
                if Note."Carrier Code" = '' then begin
                    if StrLen(Note."Carrier Name") > MaxStrLen(Note."Carrier Code") then
                        Error(TooLongErr);
                    Note."Carrier Code" := CopyStr(UpperCase(Note."Carrier Name"), 1, MaxStrLen(Note."Carrier Code"));
                    Note.Modify();
                end;
            until Note.Next() = 0;
    end;

    [EventSubscriber(ObjectType::Codeunit, Codeunit::"Upgrade Tag", OnGetPerCompanyUpgradeTags, '', false, false)]
    local procedure RegisterTag(var PerCompanyUpgradeTags: List of [Code[250]])
    begin
        PerCompanyUpgradeTags.Add(CarrierCodeTag());
    end;

    procedure CarrierCodeTag(): Code[250]
    begin
        exit('DEMO-CARRIER-CODE-20261221');
    end;
}
```

```al
codeunit 50112 "Demo Carrier Install"
{
    Subtype = Install;

    trigger OnInstallAppPerCompany()
    var
        UpgradeTag: Codeunit "Upgrade Tag";
        CarrierUpgrade: Codeunit "Demo Carrier Upgrade";
    begin
        if not UpgradeTag.HasUpgradeTag(CarrierUpgrade.CarrierCodeTag()) then
            UpgradeTag.SetUpgradeTag(CarrierUpgrade.CarrierCodeTag());
    end;
}
```

## Why each part is there

- **The old field keeps its number and type.** Removing or retyping a published field needs a destructive synchronization, which is for disposable data. `Pending` produces a warning wherever the field is still used.
- **The tag is per company** because the data is. `OnUpgradePerCompany` runs once for each company, and the tag is checked in each. Use `OnUpgradePerDatabase` and `OnGetPerDatabaseUpgradeTags` for data shared by all companies.
- **The tag is set after the move.** A failure rolls back the upgrade of that company and the next attempt starts again.
- **The loop filters on the old field and tests the new one inside.** Filtering on the field being modified changes the set under the loop.
- **The install codeunit sets the tag** so a fresh install, and a company created later, never run the move over empty data. The subscriber registers the tag for new companies.
- **For compatible direct column copies consider `DataTransfer`** only after checking the mapping. It does not reproduce this conversion. It copies columns in one statement, runs only in upgrade code and fires no triggers or events (version 21 and later).

## Test before release

| Case | Expected |
| --- | --- |
| Fresh install | Tag present, no rows changed |
| Upgrade from version 1 with data in two companies | Every named carrier has a code in both, counts equal before and after |
| Upgrade run again | No row changes |
| Row that already has a code | Left as it is |
| Failure halfway, then retry | No tag after the failure, complete after the retry |

Compiling this example proves the syntax. The five cases need a sandbox with version 1 installed.

Source: [upgrading extensions](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-upgrading-extensions), [data transfer](https://learn.microsoft.com/dynamics365/business-central/dev-itpro/developer/devenv-data-transfer).

Start the migration plan by stating which legacy field ID remains unchanged and how to verify it after migration.
