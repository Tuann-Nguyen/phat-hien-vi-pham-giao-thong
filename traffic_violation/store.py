"""SQLite persistence. Each operation uses a short-lived connection."""
from pathlib import Path
import json
import sqlite3
from datetime import datetime, timezone
from contextlib import contextmanager


class Store:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as db:
            db.execute('PRAGMA journal_mode=WAL')
            db.executescript('''
              CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY, payload TEXT NOT NULL);
              CREATE TABLE IF NOT EXISTS events(id TEXT PRIMARY KEY, job_id TEXT NOT NULL, payload TEXT NOT NULL);
              CREATE INDEX IF NOT EXISTS event_job ON events(job_id);
            ''')

    @contextmanager
    def connect(self):
        db = sqlite3.connect(self.path, timeout=20)
        try:
            with db:
                yield db
        finally:
            db.close()

    def save_job(self, job):
        with self.connect() as db:
            db.execute('INSERT OR REPLACE INTO jobs VALUES (?, ?)', (job['id'], json.dumps(job, ensure_ascii=False, allow_nan=False)))

    def job(self, job_id):
        with self.connect() as db:
            row = db.execute('SELECT payload FROM jobs WHERE id=?', (job_id,)).fetchone()
        return json.loads(row[0]) if row else None

    def jobs(self):
        with self.connect() as db:
            rows = db.execute('SELECT payload FROM jobs ORDER BY rowid DESC').fetchall()
        return [json.loads(row[0]) for row in rows]

    def update(self, job_id, **fields):
        job = self.job(job_id)
        if job is None:
            raise KeyError(job_id)
        job.update(fields)
        self.save_job(job)
        return job

    def add_event(self, job_id, event):
        event.update(job_id=job_id, review='pending', review_note='')
        job = self.job(job_id)
        if job is not None:
            event['video_id'] = job.get('video_id', job_id)
        # Namespacing keeps deterministic engine IDs unique across jobs.
        event['id'] = f"{job_id}-{event['id']}"
        with self.connect() as db:
            db.execute('INSERT INTO events VALUES (?, ?, ?)', (event['id'], job_id, json.dumps(event, ensure_ascii=False, allow_nan=False)))
        return event

    def events(self, job_id=None):
        with self.connect() as db:
            rows = db.execute('SELECT payload FROM events WHERE job_id=? ORDER BY rowid', (job_id,)).fetchall() if job_id else db.execute('SELECT payload FROM events ORDER BY rowid DESC').fetchall()
        return [json.loads(row[0]) for row in rows]

    def review(self, event_id, status, note):
        with self.connect() as db:
            row = db.execute('SELECT payload FROM events WHERE id=?', (event_id,)).fetchone()
            if not row:
                raise KeyError(event_id)
            event = json.loads(row[0])
            event.update(review=status, review_note=note, reviewed_at=datetime.now(timezone.utc).isoformat())
            db.execute('UPDATE events SET payload=? WHERE id=?', (json.dumps(event, ensure_ascii=False, allow_nan=False), event_id))
        return event
