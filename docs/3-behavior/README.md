# Lab 3 — Behavior

## Sequence diagram — Request Parking Permit

```mermaid
sequenceDiagram
    actor D as Driver
    participant W as Web App
    participant A as API
    participant DB as Database
    participant E as Email Service
    D->>W: Browse Parking Options
    W->>A: GET /options?driver_id
    A->>DB: Read vehicles, parking zones, permit types
    DB-->>A: Options
    A-->>W: 200 Options
    W-->>D: Show options and durations
    D->>W: Select options and request Permit
    W->>A: POST /permits
    A->>DB: Check owner, type, open zone, active Permit
    DB-->>A: Check result
    alt Invalid vehicle or type, closed zone, or active Permit
        A-->>W: 400/409 Error
        W-->>D: Show reason (and existing Permit ID for duplicate)
    else Valid request
        A->>DB: Store Submitted Permit and outbox in transaction
        DB-->>A: Permit stored, notification queued
        A-->>W: 201 Permit
        W-->>D: Show Permit and status
        opt Later notification attempt
            A->>E: Send pending email
            alt Email sent
                E-->>A: Success
                A->>DB: Mark outbox sent
                DB-->>A: Saved
            else Email unavailable
                E-->>A: Failure
                Note over A,DB: Keep pending outbox entry
            end
        end
    end
```

| UC2 | Message |
|---|---|
| 1–2 | GET /options; display options |
| 3 | POST /permits |
| 4, 4a–c | Check data and return error if invalid |
| 5–6 | Store Permit and outbox |
| 7 | 201 Permit; show status |
| 6a | Send failure; keep outbox entry |

## State machine — Permit

```mermaid
stateDiagram-v2
    [*] --> Submitted : request / queue email
    Submitted --> Approved : approve [zone open] / set validity
    Submitted --> Rejected : reject
    Submitted --> Cancelled : cancel
    Approved --> Cancelled : cancel
    Approved --> Expired : expire [validity ended]
    Rejected --> [*]
    Cancelled --> [*]
    Expired --> [*]
```

## State-event table

`Refused` означає, що стан не змінюється. Якщо guard не виконано, подія теж відхиляється.

| State | approve | reject | cancel | expire |
|---|---|---|---|---|
| Submitted | Approved [zone open] | Rejected | Cancelled | Refused |
| Approved | Refused | Refused | Cancelled | Expired [validity ended] |
| Rejected | Refused | Refused | Refused | Refused |
| Cancelled | Refused | Refused | Refused | Refused |
| Expired | Refused | Refused | Refused | Refused |

**Finding:** Driver може скасувати Permit до того, як Security Officer розгляне відкладену заявку. Якщо після скасування надійде approve, система не повинна знову активувати Permit.

**Decision:** approve дозволено тільки зі стану Submitted. Cancelled — кінцевий стан; переходу з нього у Approved немає. Це відображено в діаграмі та таблиці.
