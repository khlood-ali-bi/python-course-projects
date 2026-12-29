# برمجة: خلود علي
"""مشروع البرمجة الشيئية OOP: دوري، نظام أدوار المستشفى
التشغيل: python dawri_oop.py
المفاهيم: Class، Encapsulation، Inheritance، Polymorphism، Abstraction"""
from abc import ABC, abstractmethod


class Patient:                                   # Class: قالب المريض
    def __init__(self, number, name, phone):
        self.number = number
        self.name = name
        self.__phone = phone                     # Encapsulation: الجوال مخفي، ما ينقرأ من خارج الكلاس

    def masked_phone(self):
        return self.__phone[:2] + "•••••" + self.__phone[-2:]

    def notify(self, sender, text):              # نعطي الرقم للمرسل فقط
        sender.send(self.__phone, text)


class Sender(ABC):                               # Abstraction: كل مرسل لازم يكون عنده send
    @abstractmethod
    def send(self, phone, text): ...


class SmsSender(Sender):                         # Inheritance: يرث من Sender
    def send(self, phone, text):
        print(f"   [رسالة SMS إلى {phone[:2]}•••••{phone[-2:]}] {text}")


class ScreenSender(Sender):                      # Polymorphism: نفس الأمر send، وتصرف مختلف
    def send(self, phone, text):
        print(f"   [شاشة الصالة] {text}")


class Department:
    def __init__(self, name, floor, minutes):
        self.name, self.floor, self.minutes = name, floor, minutes
        self.waiting = []                        # طابور: أول من يدخل، أول من يخرج
        self.current = None

    def add(self, patient):
        self.waiting.append(patient)

    def call_next(self, senders):
        if not self.waiting:
            self.current = None
            return None
        self.current = self.waiting.pop(0)
        for s in senders:
            self.current.notify(s, self.message(self.current))
        return self.current

    def message(self, patient):
        return f"الآن دورك، رقم {patient.number}، {self.name}، {self.floor}"

    def wait_minutes(self):
        return (len(self.waiting) + (self.current is not None)) * self.minutes


class UrgentDepartment(Department):              # Inheritance: قسم مثل غيره، لكن الطارئ يدخل أول
    def add(self, patient, urgent=False):
        self.waiting.insert(0, patient) if urgent else super().add(patient)


class Hospital:
    def __init__(self):
        self.departments = {}
        self.senders = [SmsSender(), ScreenSender()]
        self.__last = 0                          # آخر رقم، ما أحد يغيره من برع

    def add_department(self, d):
        self.departments[d.name] = d

    def register(self, name, phone, department, **options):
        if not name.strip():
            raise ValueError("اكتب الاسم الأول")
        if not (phone.isascii() and phone.isdigit() and len(phone) == 9 and phone[0] == "7"):
            raise ValueError("رقم الجوال 9 أرقام، ويبدأ بـ 7")
        self.__last += 1
        p = Patient(self.__last, name.strip(), phone)
        self.departments[department].add(p, **options)
        return p

    def call(self, department):
        return self.departments[department].call_next(self.senders)


def demo():
    h = Hospital()
    h.add_department(Department("المختبر", "الدور الثاني", 5))
    h.add_department(UrgentDepartment("الدكتور", "الدور الأول", 10))
    for name, phone in [("أحمد", "770000001"), ("سارة", "770000002")]:
        p = h.register(name, phone, "المختبر")
        print(f"تسجيل: {p.name} رقمه {p.number}، جواله {p.masked_phone()}")
    h.register("علي", "770000003", "الدكتور")
    h.register("هدى", "770000004", "الدكتور", urgent=True)
    print("ننادي في المختبر:")
    h.call("المختبر")
    print("ننادي في الدكتور (هدى طارئة، تدخل قبل علي):")
    h.call("الدكتور")
    print("الانتظار في المختبر:", h.departments["المختبر"].wait_minutes(), "دقائق")
    try:
        h.register("خطأ", "123", "المختبر")
    except ValueError as e:
        print("رفضنا رقم غلط:", e)


if __name__ == "__main__":
    demo()
