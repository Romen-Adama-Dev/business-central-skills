# Design Business Central solutions

## Lab 1.1 · One customer, many cards

**Goal.** A customer can hold any number of loyalty cards, and a card number belongs to one customer only.

**Starter.**

```al
tableextension 50140 "LRN Customer Cards" extends Customer
{
    fields
    {
        field(50140; "LRN Card 1"; Code[20])
        {
            Caption = 'Card 1';
            DataClassification = CustomerContent;
        }
        field(50141; "LRN Card 2"; Code[20])
        {
            Caption = 'Card 2';
            DataClassification = CustomerContent;
        }
        field(50142; "LRN Card 3"; Code[20])
        {
            Caption = 'Card 3';
            DataClassification = CustomerContent;
        }
    }
}
```

**Hint.** Count how many objects change when the customer gets a fourth card. Then decide which key makes a duplicate card impossible.

**Proof.** Give one customer five cards. Try to give the fifth card's number to a second customer. Say what happens to the cards when the customer is deleted, and which object is responsible for it.
