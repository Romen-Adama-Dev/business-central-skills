codeunit 50104 "Lab Parcel Counter"
{
    procedure CreateParcel(CustomerNo: Code[20])
    var
        Parcel: Record "Lab Parcel";
        NextNo: Integer;
    begin
        NextNo := 1;
        if Parcel.FindLast() then
            NextNo := Parcel."Entry No." + 1;
        Parcel.Init();
        Parcel."Entry No." := NextNo;
        Parcel."Customer No." := CustomerNo;
        Parcel.Insert();
    end;
}
