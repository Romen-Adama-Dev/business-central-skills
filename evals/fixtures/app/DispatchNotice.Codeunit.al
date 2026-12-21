codeunit 50105 "Lab Dispatch Notice"
{
    [EventSubscriber(ObjectType::Codeunit, Codeunit::"Sales-Post", OnAfterPostSalesDoc, '', false, false)]
    local procedure NotifyDispatch(PreviewMode: Boolean)
    var
        Notice: Notification;
        PostedMsg: Label 'Sales document posted.';
    begin
        Notice.Message(PostedMsg);
        Notice.Send();
    end;
}
