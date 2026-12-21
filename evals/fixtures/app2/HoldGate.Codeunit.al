codeunit 50121 "Lab Hold Gate"
{
    [EventSubscriber(ObjectType::Codeunit, Codeunit::"Sales-Post", OnBeforePostSalesDoc, '', false, false)]
    local procedure LogAttempt(var SalesHeader: Record "Sales Header")
    var
        Attempt: Record "Lab Post Attempt";
    begin
        Attempt.Init();
        Attempt."Document No." := SalesHeader."No.";
        Attempt.Insert();
        Commit();
    end;
}
