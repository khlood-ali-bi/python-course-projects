"""مشروع هياكل البيانات: مندوب التوصيل
تصميم وبرمجة: خلود علي
المفاهيم: Queue طابور، Stack مكدس، Hash Table جدول تجزئة، Graph رسم بياني، Dijkstra أقصر طريق"""
import heapq
from collections import deque

ROADS = [("باب اليمن", "التحرير", 9), ("باب اليمن", "حدة", 14), ("باب اليمن", "شعوب", 7), ("التحرير", "شعوب", 8),
         ("التحرير", "الزبيري", 5), ("الزبيري", "حدة", 10), ("الزبيري", "الجامعة", 9), ("حدة", "السبعين", 6),
         ("الجامعة", "مذبح", 7), ("الجامعة", "الحصبة", 12), ("التحرير", "الحصبة", 11), ("شعوب", "الحصبة", 9), ("مذبح", "الحصبة", 13), ("باب اليمن", "السبعين", 13)]


class HashTable:
    """جدول تجزئة: رقم الجوال يتحول إلى رقم خانة، فنصل للزبون مباشرة"""
    def __init__(self, size=7):
        self.buckets = [[] for _ in range(size)]

    def index(self, key):
        return sum(int(d) * (i + 1) for i, d in enumerate(key)) % len(self.buckets)

    def put(self, key, value):
        bucket = self.buckets[self.index(key)]
        for pair in bucket:
            if pair[0] == key:
                pair[1] = value
                return
        bucket.append([key, value])

    def get(self, key):
        for k, v in self.buckets[self.index(key)]:
            if k == key:
                return v
        return None


class Graph:
    """المدينة: كل حي نقطة، وكل طريق خط له وقت بالدقائق"""
    def __init__(self, roads):
        self.near = {}
        for a, b, minutes in roads:
            self.near.setdefault(a, {})[b] = minutes
            self.near.setdefault(b, {})[a] = minutes

    def shortest(self, start, end):
        best, before, heap = {start: 0}, {}, [(0, start)]
        while heap:
            time, place = heapq.heappop(heap)      # أقرب مكان لم نفحصه
            if place == end:
                break
            if time > best[place]:
                continue
            for other, minutes in self.near[place].items():
                new = time + minutes
                if new < best.get(other, float("inf")):
                    best[other], before[other] = new, place
                    heapq.heappush(heap, (new, other))
        path = [end]
        while path[-1] != start:
            path.append(before[path[-1]])
        return best[end], path[::-1]


class Delivery:
    def __init__(self):
        self.orders, self.undo, self.customers, self.city = deque(), [], HashTable(), Graph(ROADS)

    def add(self, phone, name, place):
        self.customers.put(phone, name)
        self.orders.append((phone, place))         # الطابور: من يطلب أولًا يصله أولًا

    def deliver(self):
        order = self.orders.popleft()
        self.undo.append(order)                    # المكدس: نتراجع عن آخر عملية
        return order

    def cancel_last(self):
        self.orders.appendleft(self.undo.pop())


if __name__ == "__main__":
    d = Delivery()
    d.add("770000001", "أحمد", "السبعين")
    d.add("770000002", "منى", "مذبح")
    d.add("770000003", "سارة", "الحصبة")
    here = "باب اليمن"
    while d.orders:
        phone, place = d.deliver()
        minutes, path = d.city.shortest(here, place)
        print(f"{d.customers.get(phone)}: {' ← '.join(path)}، {minutes} دقيقة")
        here = place
    d.cancel_last()
    print("تراجعنا عن آخر توصيل، والباقي في الطابور:", len(d.orders))
