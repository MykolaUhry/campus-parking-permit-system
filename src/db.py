import sqlite3


def connect(path):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    return db


def init_db(db):
    db.executescript("""
        CREATE TABLE IF NOT EXISTS drivers (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE
        );
        CREATE TABLE IF NOT EXISTS vehicles (
            id INTEGER PRIMARY KEY,
            driver_id INTEGER NOT NULL REFERENCES drivers(id),
            plate_number TEXT NOT NULL UNIQUE,
            model TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS security_officers (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE
        );
        CREATE TABLE IF NOT EXISTS parking_zones (
            id INTEGER PRIMARY KEY,
            security_officer_id INTEGER NOT NULL REFERENCES security_officers(id),
            name TEXT NOT NULL UNIQUE,
            is_open INTEGER NOT NULL CHECK (is_open IN (0, 1))
        );
        CREATE TABLE IF NOT EXISTS permit_types (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL UNIQUE,
            duration_days INTEGER NOT NULL CHECK (duration_days > 0)
        );
        CREATE TABLE IF NOT EXISTS permits (
            id INTEGER PRIMARY KEY,
            vehicle_id INTEGER NOT NULL REFERENCES vehicles(id),
            parking_zone_id INTEGER NOT NULL REFERENCES parking_zones(id),
            permit_type_id INTEGER NOT NULL REFERENCES permit_types(id),
            requested_at TEXT NOT NULL,
            valid_until TEXT,
            status TEXT NOT NULL CHECK (status IN (
                'Submitted', 'Approved', 'Rejected', 'Cancelled', 'Expired'
            ))
        );
        CREATE UNIQUE INDEX IF NOT EXISTS one_active_permit
            ON permits(vehicle_id) WHERE status IN ('Submitted', 'Approved');
        CREATE TABLE IF NOT EXISTS outbox (
            id INTEGER PRIMARY KEY,
            permit_id INTEGER NOT NULL UNIQUE REFERENCES permits(id),
            recipient TEXT NOT NULL,
            subject TEXT NOT NULL,
            created_at TEXT NOT NULL,
            sent_at TEXT
        );
    """)
    # Fictional demo data only. INSERT OR IGNORE keeps data on restart.
    with db:
        db.execute("INSERT OR IGNORE INTO drivers VALUES (1, 'Demo Driver', 'driver@example.test')")
        db.execute("INSERT OR IGNORE INTO drivers VALUES (2, 'Other Driver', 'other@example.test')")
        db.execute("INSERT OR IGNORE INTO vehicles VALUES (1, 1, 'DEMO-01', 'Hatchback')")
        db.execute("INSERT OR IGNORE INTO vehicles VALUES (2, 2, 'DEMO-02', 'Sedan')")
        db.execute("INSERT OR IGNORE INTO security_officers VALUES (1, 'Demo Officer', 'officer@example.test')")
        db.execute("INSERT OR IGNORE INTO parking_zones VALUES (1, 1, 'North', 1)")
        db.execute("INSERT OR IGNORE INTO parking_zones VALUES (2, 1, 'South', 0)")
        db.execute("INSERT OR IGNORE INTO permit_types VALUES (1, 'Monthly', 30)")
