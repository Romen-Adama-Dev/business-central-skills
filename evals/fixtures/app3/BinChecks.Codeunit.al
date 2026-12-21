codeunit 50100 "Lab Bin Checks"
{
    procedure CountRows(var Rows: Record Customer): Integer
    begin
        Rows.Reset();
        exit(Rows.Count());
    end;

    procedure Average(Total: Decimal; Samples: Integer): Decimal
    begin
        exit(Total / Samples);
    end;

    procedure HasAny(var Rows: Record Customer): Boolean
    begin
        exit(Rows.IsEmpty());
    end;
}
