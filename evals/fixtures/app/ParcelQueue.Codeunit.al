codeunit 50106 "Lab Parcel Queue"
{
    procedure TotalWhenAnyReady(CustomerNo: Code[20]): Integer
    var
        Parcel: Record "Lab Parcel";
    begin
        Parcel.SetRange("Customer No.", CustomerNo);
        Parcel.SetRange(Ready, true);
        if Parcel.IsEmpty() then
            exit(0);

        Parcel.SetRange("Customer No.", CustomerNo);
        exit(Parcel.Count());
    end;
}
