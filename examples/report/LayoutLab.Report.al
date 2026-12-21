report 50100 "Layout Lab"
{
    ApplicationArea = All;
    UsageCategory = ReportsAndAnalysis;
    DefaultRenderingLayout = Standard;

    dataset
    {
        dataitem(Row; Integer)
        {
            DataItemTableView = where(Number = const(1));
            column(SequenceNo; Number) { }
        }
    }

    rendering
    {
        layout(Standard)
        {
            Type = RDLC;
            LayoutFile = './Standard.rdlc';
        }
    }
}
