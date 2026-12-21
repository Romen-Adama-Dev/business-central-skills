codeunit 50126 "Lab Customer Names"
{
    procedure Names(): Text
    var
        Customer: Record Customer;
        Result: TextBuilder;
    begin
        Customer.SetLoadFields("No.");
        if Customer.FindSet() then
            repeat
                Result.AppendLine(Customer.Name);
            until Customer.Next() = 0;
        exit(Result.ToText());
    end;
}
