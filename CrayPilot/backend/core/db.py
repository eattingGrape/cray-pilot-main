# backend/core/db.py
import pymysql
import json
from config import Config

def get_db_connection():
    return pymysql.connect(
        host=Config.DB_HOST,
        port=Config.DB_PORT,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
        database=Config.DB_NAME,
        charset='utf8mb4',
        cursorclass=pymysql.cursors.DictCursor
    )

def get_all_sites():
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT id, domain, name, updated_at FROM sites ORDER BY updated_at DESC")
            return cursor.fetchall()
    finally:
        conn.close()

def get_site_by_id(site_id):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT id, domain, name, pages_json, updated_at FROM sites WHERE id = %s", (site_id,))
            row = cursor.fetchone()
            if row:
                # 确保 pages_json 是 Python 对象
                row['pages_json'] = json.loads(row['pages_json']) if isinstance(row['pages_json'], str) else row['pages_json']
            return row
    finally:
        conn.close()

def create_or_update_site(domain, name, pages_json):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "INSERT INTO sites (domain, name, pages_json) VALUES (%s, %s, %s) "
                "ON DUPLICATE KEY UPDATE name = VALUES(name), pages_json = VALUES(pages_json), updated_at = CURRENT_TIMESTAMP",
                (domain, name, json.dumps(pages_json, ensure_ascii=False))
            )
            conn.commit()
            return cursor.lastrowid
    finally:
        conn.close()

def delete_site(site_id):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM sites WHERE id = %s", (site_id,))
            conn.commit()
            return cursor.rowcount
    finally:
        conn.close()