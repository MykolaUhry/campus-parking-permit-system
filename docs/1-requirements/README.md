# Lab 1 — Requirements

## Use case diagram

![Use case diagram](use-case-diagram.svg)

[PlantUML code](use-case-diagram.puml)

## Actors

| Actor | Мета |
|---|---|
| Driver | Переглянути варіанти паркування, подати, переглянути або скасувати заявку. |
| Security Officer | Розглянути заявки та переглянути дозволи. |
| Email Service | Надіслати повідомлення охоронцю. |

## UC2: Request Parking Permit

| Field | Value |
|---|---|
| Primary actor | Driver |
| Level | User goal |
| Precondition | Driver увійшов у систему і має зареєстрований Vehicle. |
| Success guarantee | Permit у стані Submitted і повідомлення для Security Officer збережені у базі даних. |

### Main success scenario

1. Driver запитує доступні варіанти паркування.
2. System показує автомобілі Driver, ParkingZone та PermitType з терміном дії.
3. Driver вибирає Vehicle, ParkingZone і PermitType та подає заявку.
4. System перевіряє власника Vehicle, наявність PermitType, відкритість зони та відсутність активного дозволу на Vehicle.
5. System створює Permit зі станом Submitted.
6. System ставить повідомлення для Security Officer в чергу відправлення.
7. System показує Driver створений Permit і його стан.

### Extensions

- **4a.** Vehicle не належить Driver або вибраний PermitType не існує: System відмовляє з поясненням. UC2 закінчується.
- **4b.** На Vehicle вже є активний Permit (Submitted або Approved): System відмовляє та показує ідентифікатор наявного дозволу. UC2 закінчується.
- **4c.** ParkingZone закрита або не існує: System повідомляє про це. UC2 продовжується з кроку 1.
- **6a.** Email Service тимчасово недоступний: System залишає повідомлення в черзі для повторної відправки. UC2 продовжується з кроку 7.

Активний Permit — Permit у стані Submitted або Approved. Збереження Permit і повідомлення виконується в одній транзакції.
