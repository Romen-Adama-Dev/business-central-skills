# Choose the delivery channel · AL runtime 16

Ask who installs updates and what other extensions must coexist before allocating an ID.

| Decision | Per-tenant extension (PTE) | Marketplace (AppSource) |
| --- | --- | --- |
| [Object ranges](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-object-ranges) | For a customer project start with an agreed slice of 50000–99999. Check local and dependency reservations. | Use the publisher's assigned range. The app range 70000000–74999999 is not a pool of free IDs. Check any existing partner allocation. |
| [Names and affixes](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/analyzers/appsourcecop-as0054) | Coordinate a stable naming convention across the customer's apps. | Register an affix. Configure mandatoryAffixes in AppSourceCop.json. A clean analyzer run cannot prove ownership. |
| Validation | Run [PerTenantExtensionCop](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/analyzers/pertenantextensioncop), CodeCop and UICop, then test upgrade and coexistence on an authorized sandbox. | Run [AppSourceCop](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/analyzers/appsourcecop) against the last released package, CodeCop and UICop. Follow the [submission checklist](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/devenv-checklist-submission) for supported countries and versions. |

A PTE example using a fictitious affix follows. Before public distribution, check allocation and published references. Do not renumber live data as a packaging shortcut.

```al
tableextension 50121 "LAB Customer Tier" extends Customer
{
    fields
    {
        field(50121; "LAB Tier"; Code[10])
        {
            Caption = 'Tier';
            DataClassification = CustomerContent;
        }
    }
}
```

Build with `python S/al_compilar.py . --analyzers CodeCop,UICop,PerTenantExtensionCop` for the PTE path. Replace PerTenantExtensionCop with AppSourceCop for the marketplace path. Compiling the example alone does not run either channel's validation.
