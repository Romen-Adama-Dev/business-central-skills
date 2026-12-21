pageextension 50101 "Lab Customer View" extends "Customer Card"
{
    layout
    {
        addlast(General)
        {
            field(LabLookup; Rec."Search Name")
            {
                Caption = 'Parcel lookup';
                Editable = false;
            }
        }
    }
}
