"""مشروع نظم التشغيل: من يأخذ المعالج أولًا؟
تصميم وبرمجة: خلود علي
الخوارزميات: FCFS و SJF و Priority و Round Robin، واستبدال الصفحات FIFO و LRU"""
from collections import deque

JOBS = [("متصفح", 0, 6, 2), ("موسيقى", 1, 3, 1), ("طباعة", 2, 8, 4), ("رسالة", 3, 2, 3)]   # الاسم، الوصول، المدة، الأولوية


def one_by_one(jobs, key):
    """يختار برنامجًا ويكمله: FCFS بالوصول، SJF بالأقصر، Priority بالأهم"""
    time, left, line = 0, list(jobs), []
    while left:
        ready = [j for j in left if j[1] <= time]
        if not ready:
            time = min(j[1] for j in left)
            continue
        job = min(ready, key=lambda j: (key(j), j[1]))
        line.append((job[0], time, time + job[2]))
        time += job[2]
        left.remove(job)
    return line


def round_robin(jobs, turn):
    """كل برنامج يأخذ وقتًا قصيرًا، ثم يرجع لآخر الطابور"""
    todo = deque(sorted(jobs, key=lambda j: j[1]))
    left = {j[0]: j[2] for j in jobs}
    queue, line, time = deque(), [], 0
    while todo or queue:
        while todo and todo[0][1] <= time:
            queue.append(todo.popleft())
        if not queue:
            time = todo[0][1]
            continue
        job = queue.popleft()
        run = min(turn, left[job[0]])
        line.append((job[0], time, time + run))
        time += run
        left[job[0]] -= run
        while todo and todo[0][1] <= time:
            queue.append(todo.popleft())
        if left[job[0]]:
            queue.append(job)
    return line


def average_wait(jobs, line):
    end = {name: finish for name, _, finish in line}
    return round(sum(end[n] - arrive - need for n, arrive, need, _ in jobs) / len(jobs), 2)


def page_faults(pages, frames, kind):
    memory, faults = [], 0
    for page in pages:
        if page in memory:
            if kind == "LRU":              # نقلناها للآخر لأنها استُخدمت الآن
                memory.remove(page)
                memory.append(page)
            continue
        faults += 1
        if len(memory) == frames:
            memory.pop(0)
        memory.append(page)
    return faults


WAYS = {"FCFS": lambda j: one_by_one(j, lambda x: x[1]), "SJF": lambda j: one_by_one(j, lambda x: x[2]),
        "Priority": lambda j: one_by_one(j, lambda x: x[3]), "Round Robin": lambda j: round_robin(j, 2)}

if __name__ == "__main__":
    for name, way in WAYS.items():
        line = way(JOBS)
        print(f"{name}: متوسط الانتظار {average_wait(JOBS, line)}\n   " + " | ".join(f"{n} {a}-{b}" for n, a, b in line))
    pages = [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2]
    print("\nأخطاء الصفحات بثلاث خانات: FIFO", page_faults(pages, 3, "FIFO"), "و LRU", page_faults(pages, 3, "LRU"))
