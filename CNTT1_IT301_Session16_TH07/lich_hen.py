"""Lịch hẹn khám trong ngày của Vinmec: hai giải pháp cùng giao diện, đổi giải pháp giữa chừng, đo so sánh."""
import random
import timeit


def check_code(code):
    """Có sẵn. Mã hẹn dạng VM và 4 chữ số; trả mã viết hoa."""
    c = code.strip().upper()
    if len(c) != 6 or c[:2] != "VM" or not c[2:].isdigit():
        raise ValueError("Mã hẹn phải có dạng VM và 4 chữ số")
    return c


def check_time(text):
    """Có sẵn. Giờ khám HH:MM từ 07:00 đến 17:00."""
    t = text.strip()
    if not (len(t) == 5 and t[2] == ":" and t[:2].isdigit() and t[3:].isdigit()) or int(t[3:]) > 59 \
            or not "07:00" <= t <= "17:00":
        raise ValueError("Giờ khám phải có dạng HH:MM từ 07:00 đến 17:00")
    return t


class ScheduleV1:
    """Giải pháp 1: thêm vào cuối rồi xếp lại cả lịch. Lỗi: mã sai, mã trùng ("Mã hẹn đã có: <mã>"), giờ sai, lịch trống ("Không còn lịch hẹn")."""

    def __init__(self, items=()):
        # Tự chọn cách lưu lịch; items là các cặp (giờ, mã) đã theo thứ tự khám (dùng khi đổi giải pháp).
        self.lst = [[time,code] for time,code in items]

    def add(self, code, time_text):
        """Thêm lịch hẹn; trả vị trí (đếm từ 1) của lịch hẹn trong lịch đã xếp."""
        check = check_code(code)
        verify = check_time(time_text)
        for i in self.lst:
            if i[1]==check:
                raise ValueError(f"Mã hẹn đã có: {check}")
        self.lst.append([verify,check])
        for i in range(len(self.lst)-1):
            idx = i
            for j in range(i+1,len(self.lst)):
                if self.lst[idx][0]>self.lst[j][0] or (self.lst[idx][0]==self.lst[j][0] and self.lst[idx][1]>self.lst[j][1]):
                    idx = j
            self.lst[i],self.lst[idx] = self.lst[idx],self.lst[i]      
        return self.lst.index([verify,check])+1

    def pop_next(self):
        """Lấy ra lịch hẹn sớm nhất; trả (giờ, mã)."""
        if len(self.lst)==0:
            raise ValueError("Không còn lịch hẹn")
        for i in range(len(self.lst)-1):
            idx = i
            for j in range(i+1,len(self.lst)):
                if self.lst[idx][0]>self.lst[j][0]or (self.lst[idx][0]==self.lst[j][0] and self.lst[idx][1]>self.lst[j][1]):
                    idx = j
            self.lst[i],self.lst[idx] = self.lst[idx],self.lst[i]            
        time,code =  self.lst.pop(0)
        return (time,code)
    def snapshot(self):
        """List (giờ, mã) theo thứ tự khám (bản chép)."""
        for i in range(len(self.lst)-1):
            idx = i
            for j in range(i+1,len(self.lst)):
                if self.lst[idx][0]>self.lst[j][0]or (self.lst[idx][0]==self.lst[j][0] and self.lst[idx][1]>self.lst[j][1]):
                    idx = j
            self.lst[i],self.lst[idx] = self.lst[idx],self.lst[i]   
        lst = [(i[0],i[1]) for i in self.lst]
        return lst


class ScheduleV2(ScheduleV1):
    """Giải pháp 2: cùng giao diện ScheduleV1, nhưng không được xếp lại cả lịch ở mỗi lần thêm."""

    def add(self, code, time_text):
        """Thêm lịch hẹn; trả vị trí (đếm từ 1) của lịch hẹn trong lịch đã xếp."""
        check = check_code(code)
        verify = check_time(time_text)
        swapped = False
        for i in self.lst:
            if i[1]==check:
                raise ValueError(f"Mã hẹn đã có: {check}")
        if len(self.lst)==0:
            self.lst.append([verify,check])
            return self.lst.index([verify,check])+1
        for i in range(len(self.lst)):
                if self.lst[i][0]>verify or (self.lst[i][0]==verify and self.lst[i][1]>check):
                    swapped = True
                    self.lst.insert(i,[verify,check])
                    break
        if not swapped:
            self.lst.append([verify,check])
        return self.lst.index([verify,check])+1
                        


def switch(schedule, which):
    """Tạo lịch của giải pháp which ("1" hoặc "2") với đúng dữ liệu hiện có."""
    data = schedule.snapshot()
    if which=="1":
        schedule = ScheduleV1(data)
    elif which == "2":
        schedule = ScheduleV2(data)
    else:
        raise ValueError("Giải pháp phải là 1 hoặc 2")
    return schedule


def make_schedule(kind=ScheduleV2):
    """Có sẵn. Lịch mẫu 4 lịch hẹn."""
    s = kind()
    for code, time in (("VM1001", "08:30"), ("VM1002", "07:45"), ("VM1003", "10:15"), ("VM1004", "08:30")):
        s.add(code, time)
    return s


def benchmark(sizes=(100, 200, 400)):
    """Mỗi n một dòng (n, ms giải pháp 1, ms giải pháp 2): thêm n lịch hẹn ngẫu nhiên (hạt giống 7)."""
    rows = []
    for i in sizes:
        rng = random.Random(7)
        lst = [[f"{rng.randint(7,16):02d}:{rng.randint(0,59):02d}","VM"+f"{j:04d}"] for j in range(i)]
        def runv1():
            v1 = ScheduleV1()
            for time,code in lst:
                v1.add(code,time)
        def runv2():
            v2 = ScheduleV2()
            for time,code in lst:
                v2.add(code,time)
        sv1 = timeit.timeit(
            lambda: runv1(),
            number= 1
        )
        sv2 = timeit.timeit(
            lambda: runv2(),
            number = 1
        )
        msv1 = round(sv1*1000,1)
        msv2 = round(sv2*1000,1)
        rows.append((i,msv1,msv2))
    return rows