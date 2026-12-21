codeunit 50200 Packing
{
    procedure BoxesNeeded(Units: Integer; Capacity: Integer): Integer
    begin
        if (Units < 0) or (Capacity <= 0) then
            Error(InvalidInputErr);
        if Units = 0 then
            exit(0);
        exit(1 + ((Units - 1) div Capacity));
    end;

    var
        InvalidInputErr: Label 'Provide a nonnegative quantity and a positive capacity.';
}
