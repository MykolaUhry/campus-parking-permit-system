# Lab 5 — Build and check

## Реалізація

Реалізовано UC2: Request Parking Permit. Використано Python 3.12, вбудований HTTP-сервер і SQLite. Зовнішні бібліотеки не потрібні.

| File | Призначення |
|---|---|
| `src/db.py` | Створення таблиць та демонстраційні дані. |
| `src/permits.py` | Правила, переходи станів та створення заявки. |
| `src/api.py` | HTTP API для UC2. |
| `tests/test_permits.py` | Автоматизовані тести. |

## Запуск

У корені репозиторію, в терміналі VS Code або PowerShell:

```powershell
python -m src.api
```

Сервер доступний за `http://127.0.0.1:8000`. При першому запуску автоматично створюється файл `parking.db` з тестовими даними. Зупинка — Ctrl+C. Для нового демонстраційного запуску можна вказати інший файл: `python -m src.api --db demo.db`.

В іншому терміналі:

```powershell
Invoke-RestMethod 'http://127.0.0.1:8000/options?driver_id=1'
$body = @{driver_id=1; vehicle_id=1; parking_zone_id=1; permit_type_id=1} | ConvertTo-Json
Invoke-RestMethod -Uri 'http://127.0.0.1:8000/permits' -Method Post -Body $body -ContentType 'application/json'
```

Успішна відповідь HTTP 201 (приклад фактичного запуску):

```json
{"id":1,"vehicle_id":1,"parking_zone_id":1,"permit_type_id":1,"requested_at":"2026-12-18T21:02:18+00:00","valid_until":null,"status":"Submitted"}
```

У разі повторного виконання POST з тим самим `$body` сервер повертає HTTP 409:

```json
{"error":"Vehicle already has an active permit","permit_id":1}
```

У базі залишається одна заявка, повторна не створюється. Після перезапуску можна перевірити її:

```powershell
Invoke-RestMethod 'http://127.0.0.1:8000/permits/1'
```

## State transitions

Всі переходи записані в одному місці — `src/permits.py`:

```python
TRANSITIONS = {
    ("Submitted", "approve"): "Approved",
    ("Submitted", "reject"): "Rejected",
    ("Submitted", "cancel"): "Cancelled",
    ("Approved", "cancel"): "Cancelled",
    ("Approved", "expire"): "Expired",
}
```

Функція `next_status()` перевіряє наявність переходу та guards для approve і expire. У MVP створюється лише Submitted, решта операцій представлені моделлю переходів і тестами.

## Tests

```powershell
python -m unittest discover -s tests -v
```

Результат перевірки: 10 тестів виконано, усі пройшли (OK). Перевіряються дозволені й заборонені переходи, закрита зона, чужий автомобіль, відсутній тип дозволу, повторна заявка, унікальний індекс та збереження даних після повторного відкриття бази.

## Code against the models

| № | In the models | In the code | Verdict | Decision |
|---|---|---|---|---|
| 1 | UC2, step 4, BR1–BR3 | `request_permit` перевіряє власника, тип, зону, активну заявку | Convergence | — |
| 2 | UC2, extension 4b | `request_permit` повертає 409 та `permit_id` | Convergence | — |
| 3 | Lab 2, ERD | `db.py`: таблиці, PK, FK та колонки відповідно до ERD | Convergence | — |
| 4 | Lab 2, правило про один активний Permit | `one_active_permit` partial unique index у `db.py` | Convergence | — |
| 5 | Lab 3, state machine and table | `TRANSITIONS`, `next_status` та тести станів | Convergence | — |
| 6 | Lab 3, approve / set validity, cancel, expire | HTTP-операції зміни стану та розрахунок valid_until не написані | Absence | Для MVP реалізовано тільки UC2; зміни статусів — наступна частина системи. |
| 7 | Lab 4, Web App | Є API, а Web App не розроблено | Absence | Для перевірки достатньо запитів з термінала. |
| 8 | Lab 4, ADR-001 та Email Service | `request_permit` записує outbox разом з permits, SMTP не викликається | Absence | Email Service симульований збереженням черги. |
| 9 | Lab 1, UC2 precondition — Driver signed in | `driver_id` передається в JSON; входу немає | Absence | Лише тестовий локальний MVP. Перед реальним використанням потрібна авторизація. |

## Висновок

Моделі та код узгоджені щодо створення заявок, таблиць і станів. Реалізація обмежена сценарієм UC2: інші операції, вебінтерфейс, авторизація та справжня відправка листів залишаються поза MVP.
