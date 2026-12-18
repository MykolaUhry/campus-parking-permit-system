# Lab 4 — Architecture

## C4 system context

![System context](context.svg)

## C4 container view

![Container view](containers.svg)

[Structurizr DSL](workspace.dsl)

DSL перевірено в Structurizr Playground. SVG-види відтворені локально за цією моделлю; їх можна повторно експортувати в Playground.

## Containers

| Container | Technology | Responsibility |
|---|---|---|
| Web App | HTML and JavaScript | Перегляд варіантів паркування та заявок. |
| API | Python HTTP server | Перевірка правил, створення Permit, робота з повідомленнями. |
| Database | SQLite | Зберігання даних та черги повідомлень. |

## ADR-001 — Зберігати повідомлення в outbox

**Status:** Accepted

**Context:** Email Service може бути недоступний у момент подання заявки. Заявка має зберігатися навіть тоді, коли лист не відправлено.

**Decision:** API зберігає Permit і запис у таблиці outbox в одній транзакції. Повідомлення можна надіслати пізніше. Прямий синхронний виклик SMTP під час створення заявки відхилено: його помилка може завадити оформленню дозволу.

**Consequences:** заявка та повідомлення не губляться окремо. Потрібна додаткова таблиця і механізм повторної відправки; охоронець може отримати лист із затримкою. В MVP фактична відправка ще не реалізована.

Рішення видно в ERD (`outbox`) і в sequence diagram (збереження заявки та черги в транзакції).
