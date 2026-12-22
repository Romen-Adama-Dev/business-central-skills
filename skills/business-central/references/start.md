# Your first hour with AL

Business Central is the application. AL is the language used to extend it. An extension packages objects into an .app file. A table stores data, a page displays it and a codeunit groups procedures. A page extension can add a field to a screen without changing how the data is stored.

## Choose a starting point

1. Ask what the user wants to see in Business Central. If they only want to explore, use the example below. No environment yet? Walk through the code and run the offline planning exercise in [Automation](automation.md).
2. In VS Code with Microsoft's AL Language extension, open a folder containing app.json. For a new learning project use **AL: Go!**, select a version compatible with the intended sandbox and inspect the generated sample. Keep the generated app ID unique. Never reuse an installed app's ID for a different product.
3. Check launch settings with the user before connecting. Confirm the sandbox and company. Use **AL: Download Symbols** with authorized access. Symbols describe the tables, pages and procedures the app can reference.
4. In the project, find the page called Customer Card, its underlying Customer table and the Search Name field. Use the symbol reader or Go to Definition. Inspect whether the page already shows this field. If it does, choose another confirmed field or use this as a reading exercise.

## Make one visible change

Use an available pageextension ID from the app's range. Save the example as `DemoCustomerSearch.PageExt.al`. The sample assumes 50100 is free, the target page has a General group and the field is available. Replace those assumptions from the local symbols. Follow the project's namespace conventions. Modern namespaced projects may need `using Microsoft.Sales.Customer;` after their namespace declaration.

```al
pageextension 50100 "Demo Customer Search" extends "Customer Card"
{
    layout
    {
        addlast(General)
        {
            field(DemoSearchName; Rec."Search Name")
            {
                ApplicationArea = All;
                Caption = 'Search name (demo)';
                Editable = false;
                ToolTip = 'Shows the name used to search for this customer.';
            }
        }
    }
}
```

Read the code from outside in. The extension adds a control at the end of a group. Rec is the current customer. The field displays an existing value and the new control is read-only. This example does not create a new table column.

## Prove it works

- Package locally with **AL: Package** or the compiler helper. Resolve the first compiler error before chasing later diagnostics.
- With authorization, publish only to the intended sandbox. Open two customer cards with different search names. Expand the General group and look for the demo caption. Confirm the value follows the customer and cannot be changed through this control.
- Missing control? Check the installed app version, environment, page inspection, personalization and application area. Unknown symbol? Check target version, dependencies, namespace and cache before renaming anything.
- Exercise: explain why deleting this control leaves customer data intact. Then propose the additional objects and migration questions needed to store a new value.

[Microsoft Learn · Get started with AL](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-get-started)

For every first extension, explain Rec as the page’s current source record alongside the binding, even if the answer is mostly code.
