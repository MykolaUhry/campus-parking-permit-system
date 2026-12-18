# Lab 2 — Structure and data

## Class diagram

```mermaid
classDiagram
    class Driver {
        name
        email
    }
    class Vehicle {
        plateNumber
        model
    }
    class SecurityOfficer {
        name
        email
    }
    class ParkingZone {
        name
        isOpen
    }
    class PermitType {
        name
        durationDays
    }
    class Permit {
        requestedAt
        validUntil
        PermitStatus status
    }
    class PermitStatus {
        <<enumeration>>
        Submitted
        Approved
        Rejected
        Cancelled
        Expired
    }
    Driver "1" -- "0..*" Vehicle : owns
    SecurityOfficer "1" -- "0..*" ParkingZone : manages
    Vehicle "1" -- "0..*" Permit : has
    ParkingZone "1" -- "0..*" Permit : is for
    PermitType "1" -- "0..*" Permit : defines
```

- Driver володіє нулем або більше Vehicle. Vehicle має одного Driver.
- SecurityOfficer обслуговує нуль або більше ParkingZone. ParkingZone має одного SecurityOfficer.
- Vehicle може мати кілька Permit з історії. Permit належить одному Vehicle.
- Для ParkingZone може бути багато Permit, кожен Permit стосується однієї ParkingZone.
- PermitType може визначати багато Permit; кожен Permit має один PermitType.

Можливий випадок: після скасування Permit автомобіль може отримати новий. Неможливий випадок: Permit без Vehicle. Діаграма не виражає правило про єдиний активний Permit (BR2).

## ERD

```mermaid
erDiagram
    drivers ||--o{ vehicles : owns
    security_officers ||--o{ parking_zones : manages
    vehicles ||--o{ permits : has
    parking_zones ||--o{ permits : is_for
    permit_types ||--o{ permits : defines
    permits ||--|| outbox : queues
    drivers {
        integer id PK
        text name
        text email UK
    }
    vehicles {
        integer id PK
        integer driver_id FK
        text plate_number UK
        text model
    }
    security_officers {
        integer id PK
        text name
        text email UK
    }
    parking_zones {
        integer id PK
        integer security_officer_id FK
        text name UK
        boolean is_open
    }
    permit_types {
        integer id PK
        text name UK
        integer duration_days
    }
    permits {
        integer id PK
        integer vehicle_id FK
        integer parking_zone_id FK
        integer permit_type_id FK
        text requested_at
        text valid_until
        text status
    }
    outbox {
        integer id PK
        integer permit_id FK,UK
        text recipient
        text subject
        text created_at
        text sent_at
    }
```

`valid_until` відсутнє, поки заявка не схвалена. SQLite зберігає час як ISO-текст. `outbox` — технічна таблиця для повідомлень, а не клас предметної області.

## Mapping table

| Class diagram | ERD | Rule |
|---|---|---|
| Driver — Vehicle | vehicles.driver_id | 1:N, FK на стороні N |
| SecurityOfficer — ParkingZone | parking_zones.security_officer_id | 1:N, FK на стороні N |
| Vehicle — Permit | permits.vehicle_id | 1:N |
| ParkingZone — Permit | permits.parking_zone_id | 1:N |
| PermitType — Permit | permits.permit_type_id | 1:N |
| PermitStatus | permits.status | Перелік значень у CHECK |
| Permit.requestedAt | permits.requested_at | Атрибут стає колонкою |
| Driver, Vehicle та інші класи | drivers, vehicles та інші таблиці | Кожен клас отримує PK |

BR2 не можна забезпечити звичайним FK або UNIQUE на vehicle_id, бо треба зберігати історію. Використовується частковий унікальний індекс для станів Submitted та Approved. BR1 і BR3 перевіряє API.
