import sqlite3
from contextlib import closing
from app.models import EC2Instance
import os
DB_PATH = os.getenv("DB_PATH", "ec2_orchestrator.db")

def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db() -> None:
    with closing(get_connection()) as conn:
        with conn: 
            conn.execute("""
                CREATE TABLE IF NOT EXISTS instances (
                    instance_id TEXT PRIMARY KEY,
                    instance_type TEXT NOT NULL,
                    status TEXT NOT NULL,
                    cpu INTEGER NOT NULL
                )
            """)

def save_instance(instance: EC2Instance) -> None:
    with closing(get_connection()) as conn:
        with conn:
            conn.execute("""
                INSERT INTO instances (
                    instance_id, 
                    instance_type, 
                    status, 
                    cpu)
                VALUES (?, ?, ?, ?)
            """, (instance.instance_id, instance.instance_type, instance.status, instance.cpu))

def get_all_instances() -> list[dict]:
    with closing(get_connection()) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT instance_id, instance_type, status, cpu FROM instances
            """)
        return [dict(row) for row in cursor.fetchall()]

def get_instance_by_id(instance_id: str) -> dict | None:
    with closing(get_connection()) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT instance_id, instance_type, status, cpu 
            FROM instances 
            WHERE instance_id = ?
        """, (instance_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

def update_instance(instance: EC2Instance) -> None:
    with closing(get_connection()) as conn:
        with conn:
            conn.execute("""
                UPDATE instances SET status = ?, cpu = ? WHERE instance_id = ?
            """, (instance.status, instance.cpu, instance.instance_id))