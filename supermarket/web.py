# برمجة: خلود علي
"""السوبر ماركت في المتصفح. نفس منطق store.py، والشاشة في market.html"""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from store import Store, StoreError

HERE = os.path.dirname(os.path.abspath(__file__))
PORT = int(os.environ.get("PORT", 8082))
HOSTS = {f"127.0.0.1:{PORT}", f"localhost:{PORT}"}


def state(store):
    count, total, best = store.report()
    return {"products": [dict(p) for p in store.products()], "low": [p["name"] for p in store.low_stock()],
            "count": count, "total": total, "best": [dict(b) for b in best]}


def act(store, data):
    if data.get("do") == "sell":
        cart = {str(code): int(qty) for code, qty in data["cart"].items()}
        if any(qty < 1 for qty in cart.values()):
            raise StoreError("العدد غير صحيح.")
        invoice, change = store.sell(cart, data.get("paid") or "0")
        return {"receipt": store.receipt(invoice), "change": change}
    if data.get("do") == "save":
        store.save_product(*(str(data[k]) for k in ("code", "name", "price", "qty", "low")))
    return {}


class Page(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, body, kind="application/json", code=200):
        body = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def handle_request(self, data=None):
        store = Store(os.path.join(HERE, os.environ.get("MARKET_DB", "market.db")))
        try:
            extra = act(store, data) if data else {}
            self.reply({**state(store), **extra})
        except StoreError as error:               # خطأ مفهوم يظهر في الصفحة
            self.reply({"error": str(error)})
        finally:
            store.db.close()

    def do_GET(self):
        if self.headers.get("Host") not in HOSTS:
            return self.send_error(403)
        if self.path == "/":
            with open(os.path.join(HERE, "market.html"), "rb") as f:
                return self.reply(f.read(), "text/html")
        if self.path == "/api":
            return self.handle_request()
        self.send_error(404)

    def do_POST(self):
        if self.headers.get("Host") not in HOSTS or self.headers.get("Origin", "").replace("http://", "") not in HOSTS:
            return self.send_error(403)
        try:
            self.handle_request(json.loads(self.rfile.read(min(int(self.headers.get("Content-Length", 0)), 50000))))
        except (ValueError, KeyError, TypeError, AttributeError):
            self.reply({"error": "الطلب غير مفهوم."})


if __name__ == "__main__":
    print(f"http://127.0.0.1:{PORT}")
    ThreadingHTTPServer(("127.0.0.1", PORT), Page).serve_forever()
