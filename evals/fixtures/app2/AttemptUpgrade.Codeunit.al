codeunit 50125 "Lab Attempt Upgrade"
{
    Subtype = Upgrade;

    trigger OnUpgradePerCompany()
    var
        Attempt: Record "Lab Post Attempt";
    begin
        if Attempt.FindSet(true) then
            repeat
                Attempt.Retries += 1;
                Attempt.Modify();
            until Attempt.Next() = 0;
    end;
}
