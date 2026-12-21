codeunit 50123 "Lab Reassign"
{
    procedure MoveOrder(var SalesHeader: Record "Sales Header"; NewCustomerNo: Code[20])
    begin
        SalesHeader.TestField(Status, SalesHeader.Status::Open);
        SalesHeader."Sell-to Customer No." := NewCustomerNo;
        SalesHeader.Modify(true);
    end;
}
