reportextension 50101 "Layout Lab Extra" extends "Layout Lab"
{
    rendering
    {
        layout(Compact)
        {
            Type = RDLC;
            Caption = 'Compact run';
            LayoutFile = './Compact.rdlc';
        }
    }
}
