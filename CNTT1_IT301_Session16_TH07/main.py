"""Chương trình menu dòng lệnh lịch hẹn khám Vinmec. Chạy: python main.py"""
from lich_hen import make_schedule, switch, benchmark


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VINMEC - LỊCH HẸN KHÁM =====")
    print("1. Xem lịch hẹn")
    print("2. Thêm lịch hẹn")
    print("3. Gọi bệnh nhân tiếp theo")
    print("4. Chọn giải pháp")
    print("5. Đo so sánh hai giải pháp")
    print("6. Thoát")


def main():
    """Vòng lặp menu; bắt đầu với giải pháp 2; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    schedule = make_schedule()
    while True:
        show_menu()
        try:
            choice = int(input("Chọn chức năng (1-6): "))
            match choice:
                case 1:
                    try:
                        data = schedule.snapshot()
                        for i in range(len(data)):
                            print(f"{i+1}. {data[i][0]} | {data[i][1]}")
                        if not data:
                            raise ValueError("Không còn lịch hẹn")
                    except  ValueError as a:
                        print(f"Lỗi: {a}")
                case 2:
                    code = input("Mã hẹn: ")
                    time = input("Giờ khám (HH:MM): ")
                    try:
                        data = schedule.add(code,time)
                        print(f"Đã thêm, đứng thứ {data} trong lịch")
                    except ValueError as a:
                        print(f"Lỗi: {a}")
                case 3:
                    try:
                        time,code = schedule.pop_next()
                        print(f"Mời bệnh nhân {code} (hẹn {time})")
                    except ValueError as a:
                        print(f"Lỗi: {a}")
                case 4:
                    which = input("Chọn giải pháp (1 hoặc 2): ").strip()
                    try:
                        schedule = switch(schedule,which)
                        print(f"Đang dùng giải pháp {which}")
                    except ValueError as a:
                        print(f"Lỗi: {a}")
                case 5:
                    lst = benchmark()
                    print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
                    for i in lst:
                        print(f"{i[0]} | {i[1]} | {i[2]}")
                case 6:
                    print("Tạm biệt!")
                    break
                case _:
                    print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")
        except ValueError:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")


if __name__ == "__main__":
    main()
