codeunit 50102 "Lab Parcel Summary"
{
    procedure CountCustomersWithParcels(): Integer
    var
        Account: Record Customer;
        Parcel: Record "Lab Parcel";
        Total: Integer;
    begin
        if Account.FindSet() then
            repeat
                if Parcel.FindFirst() then
                    Total += 1;
            until Account.Next() = 0;
        exit(Total);
    end;
}
