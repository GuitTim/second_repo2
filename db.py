import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "nara_hei.db"


@contextmanager
def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def get_products(category: str = "Все категории", query: str = ""):
    q = query.strip().lower()
    sql = """
        SELECT p.*,
               COALESCE((SELECT MIN(o.price) FROM offers o WHERE o.product_id = p.id), p.min_price) AS best_price
        FROM products p
        WHERE (? = 'Все категории' OR p.category = ?)
          AND (? = '' OR lower(p.name) LIKE '%' || ? || '%' OR lower(p.barcode) LIKE '%' || ? || '%')
        ORDER BY best_price ASC
    """
    with get_conn() as conn:
        rows = conn.execute(sql, (category, category, q, q, q)).fetchall()
        result = []
        for r in rows:
            item = dict(r)
            offers = conn.execute(
                "SELECT shop_key, shop_name, delivery_note, price FROM offers WHERE product_id = ? ORDER BY price ASC",
                (item["id"],),
            ).fetchall()
            item["offers"] = [dict(o) for o in offers]
            result.append(item)
        return result


def get_compare_items(user_id: str = "u_tester_01"):
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM compare_items WHERE user_id = ? ORDER BY id ASC",
            (user_id,),
        ).fetchall()
        return [dict(r) for r in rows]


def add_compare_item(payload: dict, user_id: str = "u_tester_01"):
    with get_conn() as conn:
        cur = conn.execute(
            """
            INSERT INTO compare_items (user_id, product_id, product_name, category, price_label, seller_name)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                payload.get("product_id"),
                payload["product_name"],
                payload.get("category", "Все категории"),
                payload["price_label"],
                payload["seller_name"],
            ),
        )
        row = conn.execute("SELECT * FROM compare_items WHERE id = ?", (cur.lastrowid,)).fetchone()
        return dict(row)


def insert_event_log(payload: dict):
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO event_logs
                (timestamp_iso, actor_id, actor_role, session_id, action, object_type, object_id, outcome, changes_json, resolution)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                payload.get("timestamp"),
                payload.get("actor_id", "u_tester_01"),
                payload.get("actor_role", "customer"),
                payload.get("session_id", "sess_local"),
                payload["action"],
                payload["object_type"],
                str(payload["object_id"]),
                payload.get("outcome", "success"),
                json.dumps(payload["changes"], ensure_ascii=False) if payload.get("changes") is not None else None,
                payload.get("resolution"),
            ),
        )
