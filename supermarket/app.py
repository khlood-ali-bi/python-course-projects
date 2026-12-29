"""شاشة السوبر ماركت. التشغيل: python app.py"""
import ctypes
import os
import tkinter as tk
from tkinter import messagebox, ttk

from store import Store, StoreError

MAIN, DARK, SOFT, PAPER, INK = "#B8325A", "#6E1836", "#F8DCE4", "#FFF7F9", "#33202A"
FONT = "Segoe UI"


try:                                                 # خط واضح في الشاشات الحديثة
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except (AttributeError, OSError):
    pass


class App(tk.Tk):
    def __init__(self, path):
        super().__init__()
        self.store, self.cart = Store(path), {}
        self.title("سوبر ماركت خلود")
        k = self.zoom = self.winfo_fpixels("1i") / 96
        self.geometry(f"{int(1120 * k)}x{int(690 * k)}+30+10")
        self.minsize(int(980 * k), int(600 * k))
        self.configure(bg=PAPER)
        s = ttk.Style(self)
        s.theme_use("clam")
        s.configure(".", font=(FONT, 12), background=PAPER, foreground=INK)
        s.configure("Treeview", rowheight=int(36 * k), fieldbackground="white", background="white", borderwidth=0)
        s.configure("Treeview.Heading", font=(FONT, 12, "bold"), background=DARK, foreground="white", relief="flat")
        s.map("Treeview.Heading", background=[("active", DARK)])
        s.map("Treeview", background=[("selected", "#F6CFDB")], foreground=[("selected", INK)])
        top = tk.Frame(self, bg=DARK)
        top.pack(fill="x")
        tk.Label(top, text="سوبر ماركت خلود", bg=DARK, fg="white", font=(FONT, 20, "bold")).pack(side="right", padx=24, pady=12)
        tk.Label(self, text="تصميم وبرمجة: خلود علي", bg=PAPER, fg=INK, font=(FONT, 11)).pack(side="bottom", pady=6)
        self.pages, self.tabs = {}, {}
        for name, build in (("البيع", self.sale_page), ("المخزون", self.stock_page), ("تقرير اليوم", self.report_page)):
            self.tabs[name] = tk.Button(top, text=name, font=(FONT, 13, "bold"), relief="flat", bd=0, padx=20, pady=16, cursor="hand2", command=lambda n=name: self.show(n))
            self.tabs[name].pack(side="right", padx=2)
            self.pages[name] = tk.Frame(self, bg=PAPER)
            build(self.pages[name])
        self.show("البيع")

    # ---------- أدوات صغيرة ----------
    def table(self, parent, columns, height=10):
        names = [c[0] for c in columns][::-1]        # نعكس الأعمدة لأن العربي من اليمين
        t = ttk.Treeview(parent, columns=names, show="headings", height=height, selectmode="browse")
        for name, width in columns[::-1]:
            t.heading(name, text=name, anchor="e")
            t.column(name, width=int(width * self.zoom), anchor="e", stretch=name == "الصنف")
        t.tag_configure("low", background="#FFE9B0")
        return t

    def button(self, parent, text, command, color=MAIN):
        return tk.Button(parent, text=text, command=command, bg=color, fg="white" if color != SOFT else INK, activebackground=DARK, activeforeground="white", relief="flat", font=(FONT, 13, "bold"), padx=18, pady=8, cursor="hand2")

    def entry(self, parent, width=20):
        return tk.Entry(parent, font=(FONT, 14), justify="right", width=width, relief="solid", bd=1)

    def fill(self, table, rows):
        table.delete(*table.get_children())
        for key, values, tag in rows:
            table.insert("", "end", iid=key, values=values[::-1], tags=(tag,) if tag else ())

    def safe(self, action):                          # أي خطأ مفهوم يظهر كرسالة، والبرنامج لا يقف
        try:
            return action()
        except StoreError as error:
            messagebox.showwarning("تنبيه", str(error), parent=self)

    def show(self, name):
        for n in self.pages:
            self.pages[n].pack_forget()
            self.tabs[n].configure(bg=PAPER if n == name else DARK, fg=INK if n == name else "white")
        self.pages[name].pack(fill="both", expand=True, padx=24, pady=18)
        self.refresh()

    # ---------- البيع ----------
    def sale_page(self, page):
        page.columnconfigure((0, 1), weight=1, uniform="a")
        page.rowconfigure(1, weight=1)
        bar = tk.Frame(page, bg=PAPER)
        bar.grid(row=0, column=1, sticky="ew", pady=(0, 10), padx=(12, 0))
        tk.Label(bar, text="ابحث بالاسم أو الباركود", bg=PAPER, font=(FONT, 13)).pack(side="right", padx=(10, 0))
        self.search = self.entry(bar)
        self.search.pack(side="right", fill="x", expand=True)
        self.search.bind("<KeyRelease>", lambda e: self.refresh())
        self.search.bind("<Return>", lambda e: self.add_first())
        self.goods = self.table(page, [("الصنف", 200), ("السعر", 90), ("الموجود", 80)])
        self.goods.grid(row=1, column=1, sticky="nsew", padx=(12, 0))
        self.goods.bind("<Double-1>", lambda e: self.add())
        self.button(page, "أضف للسلة", self.add).grid(row=2, column=1, sticky="ew", padx=(12, 0), pady=(10, 0))
        tk.Label(page, text="السلة", bg=PAPER, font=(FONT, 16, "bold")).grid(row=0, column=0, sticky="e")
        self.basket = self.table(page, [("الصنف", 180), ("السعر", 80), ("العدد", 60), ("المجموع", 90)])
        self.basket.grid(row=1, column=0, sticky="nsew", padx=(0, 12))
        pay = tk.Frame(page, bg=PAPER)
        pay.grid(row=2, column=0, sticky="ew", padx=(0, 12), pady=(10, 0))
        self.sum_label = tk.Label(pay, bg=PAPER, fg=MAIN, font=(FONT, 20, "bold"))
        self.sum_label.pack(side="right")
        self.button(pay, "نقص واحد", self.minus, SOFT).pack(side="left")
        pay2 = tk.Frame(page, bg=PAPER)
        pay2.grid(row=3, column=0, sticky="ew", padx=(0, 12), pady=(10, 0))
        tk.Label(pay2, text="المدفوع", bg=PAPER, font=(FONT, 13)).pack(side="right", padx=(10, 0))
        self.paid = self.entry(pay2, 12)
        self.paid.pack(side="right")
        self.paid.bind("<Return>", lambda e: self.sell())
        self.button(pay2, "بيع وحفظ الفاتورة", self.sell, DARK).pack(side="left")

    def add(self, code=None):
        code = code or (self.goods.selection() or [None])[0]
        if not code:
            return messagebox.showinfo("تنبيه", "اختر صنفًا من القائمة أولًا.", parent=self)
        p = self.store.get(code)
        if self.cart.get(code, 0) >= p["qty"]:
            return messagebox.showwarning("تنبيه", f"الموجود من {p['name']}: {p['qty']} فقط.", parent=self)
        self.cart[code] = self.cart.get(code, 0) + 1
        self.refresh()

    def add_first(self):                             # قارئ الباركود يكتب الرقم ثم Enter
        rows = self.store.products(self.search.get())
        if rows:
            self.add(rows[0]["code"])
            self.search.delete(0, "end")
            self.refresh()

    def minus(self):
        for code in self.basket.selection():
            self.cart[code] -= 1
            if not self.cart[code]:
                del self.cart[code]
        self.refresh()

    def sell(self):
        done = self.safe(lambda: self.store.sell(self.cart, self.paid.get() or "0"))
        if done:
            self.cart = {}
            self.paid.delete(0, "end")
            self.refresh()
            text = self.store.receipt(done[0])
            folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "invoices")
            os.makedirs(folder, exist_ok=True)
            with open(os.path.join(folder, f"{done[0]}.txt"), "w", encoding="utf-8-sig") as f:
                f.write(text)
            messagebox.showinfo("تم البيع", text, parent=self)

    # ---------- المخزون ----------
    def stock_page(self, page):
        page.columnconfigure(0, weight=1)
        page.rowconfigure(0, weight=1)
        self.stock = self.table(page, [("الباركود", 110), ("الصنف", 260), ("السعر", 110), ("الكمية", 90), ("حد التنبيه", 100), ("الحالة", 110)])
        self.stock.grid(row=0, column=0, sticky="nsew")
        self.stock.bind("<<TreeviewSelect>>", self.pick)
        form = tk.Frame(page, bg=PAPER)
        form.grid(row=1, column=0, sticky="ew", pady=(14, 0))
        self.fields = {}
        for i, (key, text, width) in enumerate((("code", "الباركود", 10), ("name", "الصنف", 24), ("price", "السعر", 9), ("qty", "الكمية", 8), ("low", "حد التنبيه", 8))):
            tk.Label(form, text=text, bg=PAPER, font=(FONT, 12)).grid(row=0, column=9 - i, sticky="e", padx=6)
            self.fields[key] = self.entry(form, width)
            self.fields[key].grid(row=1, column=9 - i, padx=6)
        self.button(form, "حفظ الصنف", self.save).grid(row=1, column=0, padx=6)

    def pick(self, event):
        for code in self.stock.selection():
            p = self.store.get(code)
            for key, box in self.fields.items():
                box.delete(0, "end")
                box.insert(0, p[key])

    def save(self):
        def work():
            self.store.save_product(*(self.fields[k].get() for k in ("code", "name", "price", "qty", "low")))
            for box in self.fields.values():
                box.delete(0, "end")
            self.refresh()
        self.safe(work)

    # ---------- التقرير ----------
    def report_page(self, page):
        self.numbers = tk.Label(page, bg=PAPER, fg=MAIN, font=(FONT, 20, "bold"), justify="right", anchor="e")
        self.numbers.pack(fill="x", pady=(0, 12))
        self.best = self.table(page, [("الصنف", 300), ("العدد المباع", 140), ("المبلغ", 160)], 8)
        self.best.pack(fill="x")
        self.warn = tk.Label(page, bg=PAPER, font=(FONT, 14), justify="right", anchor="e")
        self.warn.pack(fill="x", pady=16)

    def refresh(self):
        self.fill(self.goods, [(p["code"], (p["name"], f"{p['price']:,}", p["qty"] - self.cart.get(p["code"], 0)), None) for p in self.store.products(self.search.get())])
        self.fill(self.basket, [(c, (self.store.get(c)["name"], f"{self.store.get(c)['price']:,}", n, f"{self.store.get(c)['price'] * n:,}"), None) for c, n in self.cart.items()])
        self.sum_label.configure(text=f"المجموع: {self.store.total(self.cart):,} ريال")
        self.fill(self.stock, [(p["code"], (p["code"], p["name"], f"{p['price']:,}", p["qty"], p["low"], "قرب ينتهي" if p["qty"] <= p["low"] else "متوفر"), "low" if p["qty"] <= p["low"] else None) for p in self.store.products()])
        count, total, best = self.store.report()
        self.numbers.configure(text=f"مبيعات اليوم: {total:,} ريال، من {count} فاتورة")
        self.fill(self.best, [(str(i), (b["name"], b["qty"], f"{b['money']:,}"), None) for i, b in enumerate(best)])
        self.warn.configure(text="لازم نشتري: " + ("، ".join(p["name"] for p in self.store.low_stock()) or "لا شيء، المخزون كافي"))


if __name__ == "__main__":
    App(os.path.join(os.path.dirname(os.path.abspath(__file__)), "market.db")).mainloop()
