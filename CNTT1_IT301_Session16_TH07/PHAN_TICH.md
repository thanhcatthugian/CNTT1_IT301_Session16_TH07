# Phân tích và thiết kế: lịch hẹn Vinmec

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem lịch hẹn | `1` (`int`) | Danh sách `1. HH:MM \| VMxxxx`, ... | `Lỗi: Không còn lịch hẹn` (khi lịch rỗng) |
| 2. Thêm lịch hẹn | `2` (`int`), `code` (`str`: `VM` + 4 chữ số), `time_text` (`str`: `HH:MM` từ `07:00` đến `17:00`) | `Đã thêm, đứng thứ <pos> trong lịch` | `Lỗi: Mã hẹn phải có dạng VM và 4 chữ số`<br>`Lỗi: Giờ khám phải có dạng HH:MM từ 07:00 đến 17:00`<br>`Lỗi: Mã hẹn đã có: <mã>` |
| 3. Gọi bệnh nhân tiếp theo | `3` (`int`) | `Mời bệnh nhân <mã> (hẹn <giờ>)` | `Lỗi: Không còn lịch hẹn` |
| 4. Chọn giải pháp | `4` (`int`), `which` (`str`: `"1"` hoặc `"2"`) | `Đang dùng giải pháp <which>` | `Lỗi: Giải pháp phải là 1 hoặc 2` |
| 5. Đo so sánh hai giải pháp | `5` (`int`) | Bảng gồm tiêu đề `n \| giải pháp 1 (ms) \| giải pháp 2 (ms)` và các dòng đo cho `n = 100, 200, 400` | Không có |
| 6. Thoát | `6` (`int`) | `Tạm biệt!` và kết thúc chương trình | Không có |
| Nhập sai lựa chọn menu | Số ngoài `1..6` hoặc chuỗi không phải số | — | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` |

## 2. Luồng chương trình

```text
Bắt đầu (main.py)
  │
  ▼
Khởi tạo lịch mẫu bằng ScheduleV2 (make_schedule)
  │
  ▼
┌─► In menu chính (show_menu) & nhập lựa chọn (1-6)
│     ├── Không phải số / ngoài 1-6 ──► In lỗi lựa chọn không hợp lệ ──┐
│     ├── 1: Gọi schedule.snapshot() ──► In danh sách (giờ | mã)       │
│     ├── 2: Nhập code, time ──► schedule.add() (bắt ValueError)       │
│     ├── 3: Gọi schedule.pop_next() (bắt ValueError)                  │
│     ├── 4: Nhập 1/2 ──► schedule = switch(schedule, which)           │
│     ├── 5: Gọi benchmark() ──► In bảng thời gian (ms)                │
│     └── 6: In "Tạm biệt!" ──► Dừng vòng lặp & Kết thúc               │
└──────────────────────────────────────────────────────────────────────┘
```

- Dữ liệu lịch được lưu trong `self.lst` dưới dạng danh sách các cặp `[giờ, mã]`, luôn giữ thứ tự ưu tiên: **giờ khám tăng dần**, nếu trùng giờ thì **mã hẹn tăng dần**.
- Khi đổi giải pháp (`switch`), chương trình gọi `schedule.snapshot()` để lấy bản chép dữ liệu hiện có rồi truyền vào constructor của `ScheduleV1` hoặc `ScheduleV2`, giữ nguyên toàn bộ trạng thái lịch hẹn.

## 3. Hai giải pháp: ý tưởng, hình, mã giả

### Giải pháp 1 (`ScheduleV1`): Thêm vào cuối rồi xếp lại cả lịch

- **Ý tưởng:** Kiểm tra hợp lệ và trùng mã -> nối phần tử mới `[giờ, mã]` vào cuối danh sách -> chạy **Selection Sort** sắp xếp lại toàn bộ danh sách.
- **Minh họa (thêm `VM1005` lúc `07:00` vào lịch mẫu):**

```text
Lịch mẫu hiện có:
  [07:45|VM1002, 08:30|VM1001, 08:30|VM1004, 10:15|VM1003]

Thêm (07:00|VM1005) vào cuối:
  [07:45|VM1002, 08:30|VM1001, 08:30|VM1004, 10:15|VM1003, 07:00|VM1005]

Chạy Selection Sort xếp lại toàn bộ danh sách:
  [07:00|VM1005, 07:45|VM1002, 08:30|VM1001, 08:30|VM1004, 10:15|VM1003]
```

- **Mã giả `ScheduleV1.add(code, time_text)`:**

```text
c = check_code(code); t = check_time(time_text)
nếu c đã tồn tại trong self.lst: báo lỗi "Mã hẹn đã có: c"
thêm [t, c] vào cuối self.lst
for i từ 0 đến n - 2:
    idx = i
    for j từ i + 1 đến n - 1:
        nếu self.lst[j] < self.lst[idx]: idx = j
    đổi chỗ self.lst[i] và self.lst[idx]
trả về vị trí của [t, c] + 1
```

### Giải pháp 2 (`ScheduleV2`): Duyệt tìm vị trí và chèn trực tiếp

- **Ý tưởng:** Kế thừa `ScheduleV1` (dùng chung `pop_next()`, `snapshot()`), chỉ ghi đè `add()`. Vì `self.lst` luôn được giữ thứ tự tăng dần sẵn, khi thêm phần tử mới chỉ cần duyệt một lần từ đầu để tìm phần tử đầu tiên lớn hơn `[giờ, mã]` và `insert()` vào trước đó, rồi trả về ngay `i + 1` (hoặc `append()` vào cuối và trả về `len(self.lst)`).
- **Minh họa (thêm `VM1005` lúc `07:00` vào lịch mẫu):**

```text
Lịch mẫu hiện có:
  [07:45|VM1002, 08:30|VM1001, 08:30|VM1004, 10:15|VM1003]

Thêm (07:00|VM1005):
  - i=0: 07:45 > 07:00 -> chèn vào vị trí 0 và trả về 1 ngay!

Kết quả:
  [07:00|VM1005, 07:45|VM1002, 08:30|VM1001, 08:30|VM1004, 10:15|VM1003]
```

- **Mã giả `ScheduleV2.add(code, time_text)`:**

```text
c = check_code(code); t = check_time(time_text)
nếu c đã tồn tại trong self.lst: báo lỗi "Mã hẹn đã có: c"
nếu self.lst rỗng:
    append [t, c]; trả về 1
for i từ 0 đến n - 1:
    nếu self.lst[i] > [t, c]:
        insert [t, c] tại i; trả về i + 1
append [t, c]
trả về len(self.lst)
```

## 4. Số phép so sánh mỗi lần thêm

Giả sử trong lịch hiện có `k` phần tử (sau khi thêm có `n = k + 1` phần tử):

- **Kiểm tra trùng mã (cả hai giải pháp):**
  - Tối đa `k` phép so sánh `i[1] == check`.
- **Giải pháp 1 (`ScheduleV1.add`):**
  - Selection Sort trên `n` phần tử luôn thực hiện cố định `n * (n - 1) / 2` (xấp xỉ `n^2 / 2`) phép so sánh thứ tự.
  - Không phụ thuộc dữ liệu đã gần đúng thứ tự hay chưa (trường hợp tốt nhất, trung bình và xấu nhất đều là `O(n^2)`).
  - Thêm `n` lịch hẹn liên tiếp từ lịch rỗng: tổng số phép so sánh cỡ `O(n^3)`.
- **Giải pháp 2 (`ScheduleV2.add`):**
  - Duyệt tìm vị trí chèn dừng ngay khi gặp phần tử lớn hơn:
    - Tốt nhất (chèn đầu lịch): `1` phép so sánh thứ tự.
    - Trung bình: khoảng `k / 2` phép so sánh thứ tự.
    - Xấu nhất (chèn cuối lịch): `k` phép so sánh thứ tự.
  - Độ phức tạp mỗi lần thêm là `O(n)`. Thêm `n` lịch hẹn liên tiếp từ lịch rỗng: tổng số phép so sánh cỡ `O(n^2)`.

## 5. So sánh 5 tiêu chí và số đo

| Tiêu chí | Giải pháp 1 (`ScheduleV1`) | Giải pháp 2 (`ScheduleV2`) |
|---|---|---|
| Tốc độ | `add()` chậm (`O(n^2)`) vì mỗi lần thêm đều xếp lại toàn bộ lịch; `n = 400` mất `7584.6 ms` | `add()` nhanh hơn rất nhiều (`O(n)`) vì chỉ duyệt tìm vị trí và chèn trực tiếp; `n = 400` mất `28.7 ms` |
| Bộ nhớ | `O(1)` bộ nhớ phụ (sắp xếp tại chỗ trên `self.lst`) | `O(1)` bộ nhớ phụ (chèn trực tiếp vào `self.lst`) |
| Độ dễ đọc | Dễ hiểu về mặt ý tưởng (thêm cuối rồi Selection Sort), nhưng code lặp dài hơn | Ngắn gọn, trực quan hơn vì tận dụng danh sách đã có thứ tự |
| Dễ bảo trì | Dễ bảo trì, ít logic rẽ nhánh nhưng không có lợi khi cần tối ưu hàm thêm | Dễ bảo trì vì kế thừa trực tiếp `ScheduleV1` (tái sử dụng `pop_next()`, `snapshot()`) |
| Phù hợp bối cảnh | Chỉ phù hợp khi số lịch hẹn rất ít (vài chục lượt) | Rất phù hợp cho bệnh viện Vinmec có hàng nghìn lịch hẹn thêm liên tục trong ngày |

### Kết quả đo (`benchmark(sizes=(100, 200, 400))`, hạt giống `7`)

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---|---|---|
| 100 | 179.7 | 2.5 |
| 200 | 1386.0 | 21.6 |
| 400 | 7584.6 | 28.7 |

Phiên bản Python, máy đo: Python 3.14.5, Windows 10 

## 6. Lựa chọn

Chọn **Giải pháp 2 (`ScheduleV2`)** làm mặc định cho chương trình (`make_schedule(kind=ScheduleV2)`):

- Hai giải pháp cho kết quả nghiệp vụ hoàn toàn giống nhau và cùng giao diện nên có thể chuyển đổi qua lại bằng `switch()`.
- `ScheduleV2.add()` không sắp xếp lại toàn bộ danh sách ở mỗi lần thêm mà chỉ chèn đúng vị trí (`O(n)` thay vì `O(n^2)`), giúp tiết kiệm rất nhiều phép so sánh và thời gian chạy khi số lượng lịch hẹn trong ngày tăng lên (đặc biệt khi `n` từ vài trăm đến 5.000 lịch).