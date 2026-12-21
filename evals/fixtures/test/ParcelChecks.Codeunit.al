codeunit 50110 "Lab Parcel Checks"
{
    Subtype = Test;

    [Test]
    procedure EmptyCustomerQueue()
    var
        Queue: Codeunit "Lab Parcel Queue";
        Parcel: Record "Lab Parcel";
        UnexpectedCountErr: Label 'Expected an empty queue.';
    begin
        Parcel.SetRange("Customer No.", 'LAB-EMPTY');
        if not Parcel.IsEmpty() then
            Error(UnexpectedCountErr);
        if Queue.TotalWhenAnyReady('LAB-EMPTY') <> 0 then
            Error(UnexpectedCountErr);
    end;
}
