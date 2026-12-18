# Campus Parking Permit System

**Студент:** Угринюк Микола Васильович  
**Варіант:** 21

Система призначена для оформлення дозволів на паркування біля університету. Driver подає заявку на дозвіл для свого автомобіля, а Security Officer її розглядає. Без системи заявки можуть загубитися в листуванні, а на один автомобіль можуть видати кілька дозволів. Система зберігає заявки, перевіряє їх і повідомляє охоронця про нову заявку.

## Основні відомості

| Назва | Значення |
|---|---|
| Human roles | Driver, Security Officer |
| Main use case | Request Parking Permit (UC2) |
| Object with a life cycle | Permit |
| States | Submitted, Approved, Rejected, Cancelled, Expired |
| External system | Email Service |

## Business rules

| ID | Правило |
|---|---|
| BR1 | Driver може подати заявку тільки на власний Vehicle. |
| BR2 | Для одного Vehicle дозволено не більше одного активного Permit (Submitted або Approved). |
| BR3 | Заявку можна подати тільки в відкриту ParkingZone і на існуючий PermitType. |
| BR4 | Новий Permit має стан Submitted. Перехід в Approved можливий лише з Submitted, якщо зона відкрита. |
| BR5 | Закриті стани Rejected, Cancelled і Expired не можна змінювати. Approved переходить в Expired після закінчення терміну дії. |
| BR6 | Заявка та повідомлення охоронцю зберігаються разом; недоступність Email Service не скасовує заявку. |

## Лабораторні роботи

- [Лабораторна 1 — Requirements](docs/1-requirements/)
- [Лабораторна 2 — Structure and data](docs/2-structure/)
- [Лабораторна 3 — Behavior](docs/3-behavior/)
- [Лабораторна 4 — Architecture](docs/4-architecture/)
- [Лабораторна 5 — Build and check](docs/5-build/)
- [AI log](docs/ai-log.md)

Запуск і перевірка програми описані в лабораторній 5.
