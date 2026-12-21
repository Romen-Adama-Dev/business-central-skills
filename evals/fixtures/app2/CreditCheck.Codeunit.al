codeunit 50122 "Lab Credit Check"
{
    procedure OverLimit(CustomerNo: Code[20]): Boolean
    var
        Customer: Record Customer;
    begin
        Customer.Get(CustomerNo);
        exit(Customer."Balance (LCY)" > Customer."Credit Limit (LCY)");
    end;
}
