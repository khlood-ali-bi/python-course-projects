# برمجة: خلود علي
"""منطق السوبر ماركت: المخزون والبيع والتقارير. لا توجد هنا أي شاشة."""
import sqlite3
from datetime import datetime

START = [  # (الباركود، الاسم، السعر بالريال، الكمية، حد التنبيه): بيانات تجريبية
    ("1001", "أرز بسمتي 5 كيلو", 9500, 20, 5), ("1002", "سكر 1 كيلو", 1200, 40, 10),
    ("1003", "زيت طبخ 1.5 لتر", 3800, 15, 5), ("1004", "حليب مجفف", 5200, 12, 4),
    ("1005", "شاي 200 جرام", 1800, 25, 6), ("1006", "دقيق 2 كيلو", 1700, 30, 8),
    ("1007", "تونة", 900, 50, 12), ("1008", "ماء 1.5 لتر", 300, 60, 15),
    ("1009", "بسكويت", 200, 4, 10), ("1010", "صابون", 600, 3, 6)]


class StoreError(Exception):
    """خطأ مفهوم نعرضه للمستخدم"""


def western(text):
    return str(text).translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")).strip()


def number(text, name, least=0):
    text = western(text).replace(",", "")
    if not (text.isascii() and text.isdigit()) or int(text) < least:
        raise StoreError(f"{name}: اكتب رقمًا صحيحًا من {least} أو أكثر.")
    return int(text)


class Store:
    def __init__(self, path="market.db"):
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
        PRAGMA foreign_keys = ON;
        CREATE TABLE IF NOT EXISTS products (
          code TEXT PRIMARY KEY, name TEXT NOT NULL,
          price INTEGER NOT NULL CHECK (price > 0), qty INTEGER NOT NULL CHECK (qty >= 0), low INTEGER NOT NULL DEFAULT 5);
        CREATE TABLE IF NOT EXISTS invoices (
          id INTEGER PRIMARY KEY, at TEXT NOT NULL, total INTEGER NOT NULL, paid INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS lines (
          invoice INTEGER NOT NULL REFERENCES invoices(id), code TEXT NOT NULL REFERENCES products(code),
          name TEXT NOT NULL, price INTEGER NOT NULL, qty INTEGER NOT NULL CHECK (qty > 0), PRIMARY KEY (invoice, code));
        """)
        if not self.db.execute("SELECT 1 FROM products").fetchone():
            with self.db:
                self.db.executemany("INSERT INTO products VALUES (?,?,?,?,?)", START)

    # ---------- المخزون ----------
    def products(self, word=""):
        return self.db.execute("SELECT * FROM products WHERE code = ? OR name LIKE ? ORDER BY name", (western(word), f"%{word.strip()}%")).fetchall()

    def get(self, code):
        row = self.db.execute("SELECT * FROM products WHERE code = ?", (western(code),)).fetchone()
        if not row:
            raise StoreError("هذا الصنف غير موجود.")
        return row

    def save_product(self, code, name, price, qty, low):
        code, name = western(code), name.strip()
        if not code or not name:
            raise StoreError("اكتب الباركود واسم الصنف.")
        data = (code, name, number(price, "السعر", 1), number(qty, "الكمية"), number(low, "حد التنبيه"))
        with self.db:   # لو الباركود موجود يتعدل، وإلا ينضاف
            self.db.execute("""INSERT INTO products VALUES (?,?,?,?,?) ON CONFLICT(code) DO UPDATE
                SET name = excluded.name, price = excluded.price, qty = excluded.qty, low = excluded.low""", data)

    def low_stock(self):
        return self.db.execute("SELECT * FROM products WHERE qty <= low ORDER BY qty").fetchall()

    # ---------- البيع ----------
    def total(self, cart):
        return sum(self.get(code)["price"] * qty for code, qty in cart.items())

    def sell(self, cart, paid):
        """cart مثل {'1001': 2}. يرجع رقم الفاتورة والباقي للزبون."""
        if not cart:
            raise StoreError("السلة فارغة.")
        paid, total = number(paid, "المدفوع"), self.total(cart)
        if paid < total:
            raise StoreError(f"المدفوع ناقص {total - paid:,} ريال.")
        with self.db:   # كل الخطوات تنجح معًا، أو تتراجع كلها
            invoice = self.db.execute("INSERT INTO invoices(at, total, paid) VALUES (?,?,?)", (datetime.now().strftime("%Y-%m-%d %H:%M"), total, paid)).lastrowid
            for code, qty in cart.items():
                p = self.get(code)
                done = self.db.execute("UPDATE products SET qty = qty - ? WHERE code = ? AND qty >= ?", (qty, code, qty))
                if done.rowcount == 0:
                    raise StoreError(f"الكمية لا تكفي: {p['name']}، الموجود {p['qty']}.")
                self.db.execute("INSERT INTO lines VALUES (?,?,?,?,?)", (invoice, code, p["name"], p["price"], qty))
        return invoice, paid - total

    def receipt(self, invoice):
        head = self.db.execute("SELECT * FROM invoices WHERE id = ?", (invoice,)).fetchone()
        rows = self.db.execute("SELECT * FROM lines WHERE invoice = ?", (invoice,)).fetchall()
        body = [f"{r['name']}\n   {r['qty']} × {r['price']:,} = {r['qty'] * r['price']:,}" for r in rows]
        return "\n".join(["سوبر ماركت خلود", f"فاتورة رقم {invoice}", head["at"], "-" * 28, *body, "-" * 28,
                          f"المجموع: {head['total']:,} ريال", f"المدفوع: {head['paid']:,}", f"الباقي: {head['paid'] - head['total']:,}"])

    # ---------- التقرير ----------
    def report(self, day=None):
        day = (day or datetime.now().strftime("%Y-%m-%d")) + "%"
        count, total = self.db.execute("SELECT COUNT(*), COALESCE(SUM(total), 0) FROM invoices WHERE at LIKE ?", (day,)).fetchone()
        best = self.db.execute("""SELECT l.name, SUM(l.qty) AS qty, SUM(l.qty * l.price) AS money FROM lines l
            JOIN invoices i ON i.id = l.invoice WHERE i.at LIKE ? GROUP BY l.code ORDER BY money DESC""", (day,)).fetchall()
        return count, total, best
