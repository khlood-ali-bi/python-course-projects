# برمجة: خلود علي
"""مشروع مبادئ البرمجة: تقرير ازدحام المستشفى
يقرأ ملف visits.csv، ويحسب كم ينتظر المريض في كل قسم، ويحفظ التقرير في report.csv
المفاهيم: ملفات، قوائم، قاموس، تكرار، شرط، دوال، معالجة أخطاء"""
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def to_minutes(time):                      # '08:30' تصير 510 دقيقة
    h, m = time.split(":")
    return int(h) * 60 + int(m)


def read_visits(path):
    rows, bad = [], 0
    with open(path, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            try:
                wait = to_minutes(r["called"]) - to_minutes(r["arrived"])
                if wait < 0:
                    raise ValueError("النداء قبل الوصول")
                rows.append({"department": r["department"], "hour": r["arrived"][:2], "wait": wait})
            except (ValueError, AttributeError, TypeError):
                bad += 1                   # سطر ناقص أو غلط: نعده ولا نوقف البرنامج
    return rows, bad


def group(rows, key):                      # نجمع أوقات الانتظار حسب القسم أو الساعة
    result = {}
    for r in rows:
        result.setdefault(r[key], []).append(r["wait"])
    return result


def average(numbers):
    return round(sum(numbers) / len(numbers), 1)


def main():
    rows, bad = read_visits(os.path.join(HERE, "visits.csv"))
    if not rows:
        print("الملف ما فيه بيانات صحيحة"); return
    deps = sorted(group(rows, "department").items(), key=lambda x: -average(x[1]))
    print(f"عدد الزيارات: {len(rows)}، وأسطر غلط: {bad}\n")
    for name, waits in deps:
        print(f"{name}: المتوسط {average(waits)} دقيقة، الأعلى {max(waits)}  {'█' * round(average(waits) / 2)}")
    hours = group(rows, "hour")
    busy = max(hours, key=lambda h: len(hours[h]))
    print(f"\nأكثر ساعة زحمة: {busy}:00، فيها {len(hours[busy])} مريض")
    print(f"النصيحة: نزيد موظف في {deps[0][0]}، الساعة {busy}:00")
    with open(os.path.join(HERE, "report.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["القسم", "عدد المرضى", "متوسط الانتظار", "أعلى انتظار"])
        for name, waits in deps:
            w.writerow([name, len(waits), average(waits), max(waits)])
    print("حفظنا التقرير في report.csv")


if __name__ == "__main__":
    main()
