"""مشروع أمن المعلومات: خزنة كلمات المرور
تصميم وبرمجة: خلود علي
لا نحفظ كلمة المرور أبدًا، نحفظ بصمتها مع ملح عشوائي (PBKDF2)، ونقفل الحساب بعد 5 محاولات"""
import hashlib
import hmac
import secrets

ROUNDS, LIMIT = 200_000, 5
COMMON = {"12345678", "password", "123456789", "qwerty123", "11111111", "iloveyou"}


def weak(password):
    """يرجع سبب الضعف، أو نصًا فارغًا إذا كانت جيدة"""
    if password.lower() in COMMON:
        return "مشهورة، والمهاجم يجربها أولًا"
    if len(password) < 12:
        return "قصيرة: استخدم 12 حرفًا أو أكثر"
    if len(set(password)) < 6:
        return "الحروف مكررة"
    return ""


def fingerprint(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, ROUNDS)


class Vault:
    def __init__(self):
        self.users = {}

    def register(self, name, password):
        if name in self.users:
            raise ValueError("الاسم موجود")
        if weak(password):
            raise ValueError(weak(password))
        salt = secrets.token_bytes(16)
        self.users[name] = {"salt": salt, "hash": fingerprint(password, salt), "wrong": 0}

    def login(self, name, password):
        user = self.users.get(name)
        saved = user or {"salt": b"0" * 16, "hash": b"", "wrong": 0}
        same = hmac.compare_digest(fingerprint(password, saved["salt"]), saved["hash"])   # نفس الوقت حتى لو الاسم غير موجود
        if not user:
            return "الاسم أو كلمة المرور غير صحيحة"
        if user["wrong"] >= LIMIT:
            return "الحساب مقفل"
        if same:
            user["wrong"] = 0
            return "أهلًا"
        user["wrong"] += 1
        return "الاسم أو كلمة المرور غير صحيحة"


if __name__ == "__main__":
    v = Vault()
    for p in ("12345678", "sanaa", "qamar bahr shajar 7"):
        print(f"{p}: {weak(p) or 'جيدة'}")
    v.register("user1", "qamar bahr shajar 7")
    v.register("user2", "qamar bahr shajar 7")
    print("\nنفس الكلمة، وبصمتان مختلفتان بسبب الملح:")
    for name, u in v.users.items():
        print("  ", name, u["hash"].hex()[:32])
    print("\nدخول صحيح:", v.login("user1", "qamar bahr shajar 7"))
    for i in range(6):
        print(f"محاولة خاطئة {i + 1}:", v.login("user1", "wrong"))
