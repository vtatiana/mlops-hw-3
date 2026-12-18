import os
import uuid
import psycopg

def get_conn():
    return   psycopg.connect(
        host= os.environ.get("POSTGRES_HOST", "postgres"),
        port= int(os.environ.get("POSTGRES_PORT", "5432")),
        user= os.environ.get("POSTGRES_USER", "mlops"),
        password= os.environ.get("POSTGRES_PASSWORD", "mlops_secret"),
        dbname= os.environ.get("POSTGRES_DB", "mlops"),
    )

def init_schema():
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS memory (
                    id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    fact TEXT NOT NULL,
                    version INT NOT NULL DEFAULT 1,
                    deleted BOOLEAN NOT NULL DEFAULT FALSE,
                    created_at TIMESTAMP DEFAULT NOW()
                )
            """)
        conn.commit()

def save_fact(user_id, fact, fact_id= None):
    fid= fact_id or str(uuid.uuid4())
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO memory (id, user_id, fact) VALUES (%s, %s, %s)",
                (fid, user_id, fact),
            )
        conn.commit()
    return   fid

def get_facts(user_id):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, fact, version FROM memory WHERE user_id = %s AND deleted = FALSE",
                (user_id,),
            )
            return   cur.fetchall()

def update_fact(fact_id, user_id, new_fact):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE memory SET fact = %s, version = version + 1 WHERE id = %s AND user_id = %s AND deleted = FALSE",
                (new_fact, fact_id, user_id),
            )
            if cur.rowcount == 0:
                return   False
        conn.commit()
    return   True

def delete_fact(fact_id, user_id):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE memory SET deleted = TRUE, version = version + 1 WHERE id = %s AND user_id = %s",
                (fact_id, user_id),
            )
            if cur.rowcount == 0:
                return   False
        conn.commit()
    return   True

def get_active_fact_ids(user_id):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id FROM memory WHERE user_id = %s AND deleted = FALSE",
                (user_id,),
            )
            return   {row[0] for row in cur.fetchall()}
