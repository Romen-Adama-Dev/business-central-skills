codeunit 50103 "Lab Parcel Intake"
{
    procedure Accept(var Parcel: Record "Lab Parcel"): Boolean
    begin
        exit(RegisterParcel(Parcel));
    end;

    [TryFunction]
    local procedure RegisterParcel(var Parcel: Record "Lab Parcel")
    begin
        Parcel.Insert();
        Parcel.TestField("Customer No.");
    end;
}
