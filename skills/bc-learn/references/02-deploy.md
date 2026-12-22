# Install, develop and deploy

## Lab 2.1 · An install that survives a reinstall

**Goal.** The app seeds one setup record on first install and can be reinstalled without losing what the customer configured.

**Starter.**

```al
table 50143 "LRN Setup"
{
    Caption = 'Learning Setup';
    DataClassification = CustomerContent;

    fields
    {
        field(1; "Primary Key"; Code[10])
        {
            Caption = 'Primary Key';
        }
        field(2; "Default Tier"; Code[20])
        {
            Caption = 'Default Tier';
        }
    }
    keys
    {
        key(PK; "Primary Key")
        {
            Clustered = true;
        }
    }
}
```

```al
codeunit 50144 "LRN Install"
{
    Subtype = Install;

    trigger OnInstallAppPerCompany()
    var
        Setup: Record "LRN Setup";
    begin
        Setup."Default Tier" := 'BASIC';
        Setup.Insert();
    end;
}
```

**Hint.** Uninstalling can keep the data. Ask what the table contains the second time the trigger runs.

**Proof.** Install, change the tier to GOLD, uninstall keeping data and install again. The tier is still GOLD and the install does not fail. Then say what a second company sees.

## Lab 2.2 · Two objects, one ID

**Goal.** Find an ID collision before the compiler does and choose the next free ID.

**Starter.** In an empty folder with an app.json whose range is 50140–50149, create two codeunits that both use 50141. Run the `business-central` skill's `al_ids.py` on the folder.

**Hint.** Read the exit code as well as the text.

**Proof.** Ask the helper for the next two free codeunit IDs. Explain why its answer is a suggestion and what else must be checked before a shared range is used.
