from datetime import datetime, timezone


class PermitError(Exception):
    def __init__(self, status, message, **details):
        super().__init__(message)
        self.status = status
        self.data = {"error": message, **details}


TRANSITIONS = {
    ("Submitted", "approve"): "Approved",
    ("Submitted", "reject"): "Rejected",
    ("Submitted", "cancel"): "Cancelled",
    ("Approved", "cancel"): "Cancelled",
    ("Approved", "expire"): "Expired",
}


def next_status(current, event, zone_open=False, validity_ended=False):
    result = TRANSITIONS.get((current, event))
    if result is None:
        raise ValueError("Transition refused")
    if event == "approve" and not zone_open:
        raise ValueError("Parking zone is closed")
    if event == "expire" and not validity_ended:
        raise ValueError("Validity has not ended")
    return result


def get_options(db, driver_id):
    if not db.execute("SELECT id FROM drivers WHERE id = ?", (driver_id,)).fetchone():
        raise PermitError(400, "Unknown driver")
    return {
        "vehicles": [dict(row) for row in db.execute(
            "SELECT id, plate_number, model FROM vehicles WHERE driver_id = ?", (driver_id,)
        )],
        "parking_zones": [dict(row) for row in db.execute("SELECT id, name, is_open FROM parking_zones")],
        "permit_types": [dict(row) for row in db.execute("SELECT id, name, duration_days FROM permit_types")],
    }


def get_permit(db, permit_id):
    row = db.execute("SELECT * FROM permits WHERE id = ?", (permit_id,)).fetchone()
    if row is None:
        raise PermitError(404, "Permit not found")
    return dict(row)


def request_permit(db, data):
    fields = ("driver_id", "vehicle_id", "parking_zone_id", "permit_type_id")
    if not isinstance(data, dict) or any(type(data.get(key)) is not int or data[key] <= 0 for key in fields):
        raise PermitError(400, "Four positive integer IDs are required")
    driver, vehicle, zone, permit_type = (data[key] for key in fields)

    # Lock the write transaction before checking existing active permits.
    with db:
        db.execute("BEGIN IMMEDIATE")
        owner = db.execute("SELECT driver_id FROM vehicles WHERE id = ?", (vehicle,)).fetchone()
        if owner is None or owner["driver_id"] != driver:
            raise PermitError(400, "Vehicle does not belong to driver")
        if not db.execute("SELECT id FROM permit_types WHERE id = ?", (permit_type,)).fetchone():
            raise PermitError(400, "Unknown permit type")
        parking_zone = db.execute("""
            SELECT z.is_open, s.email FROM parking_zones z
            JOIN security_officers s ON z.security_officer_id = s.id
            WHERE z.id = ?
        """, (zone,)).fetchone()
        if parking_zone is None or not parking_zone["is_open"]:
            raise PermitError(409, "Parking zone is unavailable")
        existing = db.execute("""
            SELECT id FROM permits WHERE vehicle_id = ? AND status IN ('Submitted', 'Approved')
        """, (vehicle,)).fetchone()
        if existing:
            raise PermitError(409, "Vehicle already has an active permit", permit_id=existing["id"])

        now = datetime.now(timezone.utc).isoformat(timespec="seconds")
        cursor = db.execute("""
            INSERT INTO permits (vehicle_id, parking_zone_id, permit_type_id, requested_at, status)
            VALUES (?, ?, ?, ?, 'Submitted')
        """, (vehicle, zone, permit_type, now))
        permit_id = cursor.lastrowid

        # Queue the notification in the same transaction as the permit.
        db.execute("""
            INSERT INTO outbox (permit_id, recipient, subject, created_at)
            VALUES (?, ?, ?, ?)
        """, (permit_id, parking_zone["email"], f"New parking permit #{permit_id}", now))
    return get_permit(db, permit_id)
