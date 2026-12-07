# database.py
# Author: Eilene Rios

import sqlite3


def query_all(db_file, sql, values=()):
    """Run a SELECT and return every row as a dictionary."""
    conn = sqlite3.connect(db_file)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(sql, values).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def query_one(db_file, sql, values=()):
    """Run a SELECT and return the first row as a dictionary, or None."""
    rows = query_all(db_file, sql, values)
    if rows == []:
        return None
    return rows[0]


def change(db_file, sql, values=()):
    """Run an INSERT or UPDATE, save it, and return the ID of the last row inserted."""
    conn = sqlite3.connect(db_file)
    cursor = conn.execute(sql, values)
    conn.commit()
    row_id = cursor.lastrowid
    conn.close()
    return row_id


def create_tables(db_file):
    """Create the tables and the sample rows, unless they are already there."""
    with open("schema.sql") as f:
        script = f.read()
    conn = sqlite3.connect(db_file)
    conn.executescript(script)
    conn.commit()
    conn.close()


def find_order(db_file, order_id):
    """Return one order, or None if there is no order with exactly this ID."""
    return query_one(db_file, "SELECT * FROM orders WHERE order_id = ?", (order_id,))


def find_product(db_file, name):
    """Return one product, or None if there is no product with exactly this name."""
    return query_one(db_file, "SELECT * FROM products WHERE name = ?", (name,))


def products_for_type(db_file, hair_type):
    """Return every product for one hair type, like curly."""
    return query_all(
        db_file,
        "SELECT * FROM products WHERE hair_type = ? ORDER BY name",
        (hair_type,),
    )


def product_names(db_file):
    """Return the name of every product, so a tool can find one inside a sentence."""
    rows = query_all(db_file, "SELECT name FROM products ORDER BY name")
    return [row["name"] for row in rows]


def add_change_request(db_file, order_id, new_product):
    """File a product swap for staff to review, and return its request number."""
    return change(
        db_file,
        "INSERT INTO change_requests (order_id, new_product) VALUES (?, ?)",
        (order_id, new_product),
    )


def find_request(db_file, number):
    """Return one change request, or None if there is no request with this number."""
    return query_one(
        db_file, "SELECT * FROM change_requests WHERE number = ?", (number,)
    )


def waiting_requests(db_file):
    """Return every change request that staff have not decided yet."""
    return query_all(
        db_file,
        "SELECT * FROM change_requests WHERE status = 'waiting' ORDER BY number",
    )


def approve_request(db_file, number):
    """Swap the product on the order, then mark the request approved."""
    request = find_request(db_file, number)
    if request is None:
        return f"There is no request {number}."
    if request["status"] != "waiting":
        return f"Request {number} is already {request['status']}."
    change(
        db_file,
        "UPDATE orders SET product = ? WHERE order_id = ?",
        (request["new_product"], request["order_id"]),
    )
    change(
        db_file,
        "UPDATE change_requests SET status = 'approved' WHERE number = ?",
        (number,),
    )
    return f"Request {number} approved."


def reject_request(db_file, number):
    """Mark the request rejected. The order is left alone."""
    request = find_request(db_file, number)
    if request is None:
        return f"There is no request {number}."
    if request["status"] != "waiting":
        return f"Request {number} is already {request['status']}."
    change(
        db_file,
        "UPDATE change_requests SET status = 'rejected' WHERE number = ?",
        (number,),
    )
    return f"Request {number} rejected."


def all_orders(db_file):
    """Return every order, for main.py to show."""
    return query_all(db_file, "SELECT * FROM orders ORDER BY order_id")


def status_report(db_file):
    """Return how many orders have each status."""
    sql = (
        "SELECT status, COUNT(*) AS orders FROM orders GROUP BY status ORDER BY status"
    )
    return query_all(db_file, sql)


def restock(db_file, name, stock):
    """Set how many of one product are in stock."""
    change(db_file, "UPDATE products SET stock = ? WHERE name = ?", (stock, name))


def reset_database(db_file):
    """Delete all three tables, then build them again from schema.sql."""
    conn = sqlite3.connect(db_file)
    conn.execute("DROP TABLE IF EXISTS change_requests")
    conn.execute("DROP TABLE IF EXISTS products")
    conn.execute("DROP TABLE IF EXISTS orders")
    conn.commit()
    conn.close()
    create_tables(db_file)
