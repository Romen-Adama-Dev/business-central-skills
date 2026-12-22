# Develop user experiences and logic by using AL

## Lab 4.1 · Moving an order to another customer

**Goal.** After the move, the order carries the new customer's name, address and bill-to customer.

**Starter.**

```al
codeunit 50148 "LRN Reassign"
{
    procedure MoveOrder(var SalesHeader: Record "Sales Header"; NewCustomerNo: Code[20])
    begin
        SalesHeader."Sell-to Customer No." := NewCustomerNo;
        SalesHeader.Modify();
    end;
}
```

**Hint.** Find the code that fills the name when a user types the number on the page, and ask whether this procedure runs it.

**Proof.** Move an order to a customer whose bill-to customer is different. Name and bill-to follow. Then say what happens when the same procedure runs from the job queue, where no dialog can open.

## Lab 4.2 · A guard that does not guard

**Goal.** An order without an external document number cannot be released.

**Starter.**

```al
codeunit 50149 "LRN Release Guard"
{
    [EventSubscriber(ObjectType::Codeunit, Codeunit::"Release Sales Document", 'OnBeforeReleaseSalesDoc', '', false, false)]
    local procedure StopEmptyReference(var SalesHeader: Record "Sales Header")
    var
        MissingMsg: Label 'The external document number is missing.';
    begin
        if SalesHeader."External Document No." = '' then
            Message(MissingMsg);
    end;
}
```

**Hint.** Ask what the release does after the message is closed.

**Proof.** An order without a reference stays open and one with a reference is released. Check the event signature with `al_simbolos.py events "Release Sales Document" OnBeforeReleaseSalesDoc --type codeunit` and say which parameters the subscriber leaves out.
