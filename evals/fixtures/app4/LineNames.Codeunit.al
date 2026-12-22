codeunit 50130 "Line Names"
{
    procedure Collect(DocumentNo: Code[20]) Names: List of [Text]
    var
        SalesLine: Record "Sales Line";
        Customer: Record Customer;
    begin
        SalesLine.SetRange("Document Type", SalesLine."Document Type"::Order);
        SalesLine.SetRange("Document No.", DocumentNo);
        if SalesLine.FindSet() then
            repeat
                Customer.Get(SalesLine."Sell-to Customer No.");
                Names.Add(Customer.Name);
            until SalesLine.Next() = 0;
    end;
}
