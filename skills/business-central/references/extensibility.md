# When the event you need does not exist

A missing event is a fact about one version. Prove it, choose a safe interim, then ask Microsoft for the event in the form their own team implements.

## 1. Prove it is missing

Search the publisher and the objects around it in the symbols of the version you ship:

```sh
python scripts/al_simbolos.py events "Sales-Post" Line
python scripts/al_simbolos.py events "Sales Line"
python scripts/al_simbolos.py source "Sales-Post" --find "procedure PostSalesLine"
python scripts/al_simbolos.py source "Sales-Post" --lines 1040-1060
```

Run from the skill folder with the target cache selected via `--symbols DIR`. The range illustrates BC 28.5 (runtime 16.0 project). Adjust it to your search result. The first `source` call gives line numbers, the second quotes the lines around the place you want the event. It needs a package that includes source. With symbols only, read the object in BCApps under `src/Layers/W1/BaseApp`, or the country layer such as `src/Layers/ES`, and say that `main` can be ahead of your version. Check the caller, the callee and the table's platform events (insert, modify, delete, validate) before deciding. Also search the newest symbols you have as well. Say which versions you searched.

## 2. Interim without copying standard code

Do not copy a standard procedure into the extension or redo its work from a broad event: both drift silently at the next update. Use the nearest existing event only when it fires in the same transaction with the data you need, and mark it as interim with the link to the request. If nothing safe exists, the change waits for the event.

## 3. Ask in BCApps

Event and other extensibility requests for the Base Application, the System Application and the first-party apps go to [microsoft/BCApps](https://github.com/microsoft/BCApps) with the [Create an extensibility request](https://github.com/microsoft/BCApps/blob/main/.github/ISSUE_TEMPLATE/extensibility-request.yaml) issue template. The older ALAppExtensions repository is archived. Customer-impacting defects go to [Microsoft support](https://aka.ms/bcsupport), and features you will not implement to [BC Ideas](https://aka.ms/bcideas).

Search existing issues first. Follow the [request guidance](https://learn.microsoft.com/en-us/dynamics365/business-central/dev-itpro/developer/create-extensibility-request). The template requires the need and the request description. Include related objects together. Suggested details follow.

- Why: the business case and why the existing events do not serve it.
- Where: object type, name and ID, the procedure or trigger, and a location in the named version. Keep private code out of the issue.
- What: the proposed signature, which parameters must be `var` and why, and the code an `IsHandled` would skip if you need one.
- Whether you will provide the implementation. The implementation checkbox is optional.

## 4. Name and sign it as Microsoft does

From the [guidelines](https://github.com/microsoft/BCApps/blob/main/.github/skills/bc-extrequest-implement/guidelines.md) Microsoft's own implementation skill follows (MIT). Check the current guidelines before submitting.

- At the start or end: `OnBefore` or `OnAfter` plus the procedure or trigger, as in `OnBeforePostSalesLine` or `OnAfterValidateQuantity`.
- In the middle: `On` + procedure + `On` + timing + action, as in `OnPostSalesLineOnBeforeValidation`. One event per anchor, never one event raised from two different places.
- Record parameters take the table name without spaces and are not abbreviated: `SalesHeader`, `ItemLedgerEntry`. Temporary records start with `Temp`.
- If needed, initialize `IsHandled` to false before calling the event. A new event with this parameter puts `var IsHandled: Boolean` last. Append new parameters to existing signatures. Add a new `IsHandled` last and never move an existing one.

## Modules with an agent map

Microsoft keeps `CLAUDE.md` maps for some first-party apps, for example [Shopify](https://github.com/microsoft/BCApps/blob/main/src/Apps/W1/Shopify/App/CLAUDE.md) and [E-Document](https://github.com/microsoft/BCApps/blob/main/src/Apps/W1/EDocument/App/CLAUDE.md). These links point to `main`, which can be ahead of the version you ship. Use them to find the right object, then confirm names and events in your own symbols.
