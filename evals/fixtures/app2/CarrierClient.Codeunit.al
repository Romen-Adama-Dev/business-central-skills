codeunit 50124 "Lab Carrier Client"
{
    procedure Ping(): Boolean
    var
        Client: HttpClient;
        Response: HttpResponseMessage;
    begin
        if not Client.Get('https://carrier.example/ping?key=demo-4f9a71c2', Response) then
            exit(false);
        exit(Response.IsSuccessStatusCode());
    end;
}
