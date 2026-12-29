# Phân tích và thiết kế: lịch suất chiếu Galaxy

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1. Xem suất chiếu** | Lựa chọn menu phụ: `sort_choice` (`str`: `"1"` hoặc `"2"`) | In từng dòng `<mã> \| <giờ> \| <tên phim> \| <k> ghế trống` (nếu `0` ghế thì in `Hết vé`), cuối danh sách in `(xếp xong sau <k> lượt)`. **Bẫy 1 (cùng khóa):** `S1` và `S5` cùng `42` ghế trống → `S1` trước. **Bẫy 2 (dừng sớm):** đã xếp chạy `1` lượt; lệch 1 cặp kề nhau chạy `2` lượt; rỗng chạy `0` lượt. **Bẫy 5 (không sửa lịch gốc):** xem liên tiếp 2 chế độ vẫn giữ nguyên thứ tự gốc. | Menu phụ khác `1`/`2`: `Lựa chọn không hợp lệ, vui lòng nhập 1 hoặc 2.` |
| **2. Thêm suất chiếu** | `code` (`str`), `film` (`str`), `time_text` (`str`), `seats_text` (`str`, số nguyên `0..200`) | Chuẩn hóa `code` bỏ khoảng trắng và viết hoa, thêm `[mã, tên phim, giờ, ghế]` vào cuối `shows`, in `Đã thêm suất <mã>`. | **Mã trống hoặc trùng (không phân biệt hoa/thường):** `Lỗi: Mã suất trống hoặc đã có: <mã>`<br>**Tên phim trống:** `Lỗi: Tên phim không được để trống`<br>**Bẫy 3 (giờ sai: `07:59`, `24:00`, `9:15`, `09:60`, `09-15`, chữ, rỗng):** `Lỗi: Giờ chiếu phải có dạng HH:MM từ 08:00 đến 23:59`<br>**Số ghế sai (không phải số nguyên `0..200`):** `Lỗi: Số ghế phải là số nguyên từ 0 đến 200` |
| **3. Đặt vé** | `code` (`str`, không phân biệt hoa/thường), `qty_text` (`str`, số nguyên `1..10`) | Trừ `qty` vào số ghế trống của suất tương ứng và in `Đặt vé thành công. Còn <k> ghế`. | **Bẫy 4 — Mã không tồn tại:** `Lỗi: Không có suất <mã>`<br>**Bẫy 4 — Đặt `0`, `11`, số âm, chữ:** `Lỗi: Số vé phải từ 1 đến 10`<br>**Bẫy 4 — Hết vé hoặc đặt quá số ghế còn lại:** `Lỗi: Suất <mã> chỉ còn <k> ghế` (không đổi số ghế gốc) |
| **4. Thoát** | `choice` (`str`: `"4"`) | In `Tạm biệt!` và kết thúc vòng lặp. | Không có. |
| **Menu chính sai** | `choice` (`str` khác `"1".."4"`) | — | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` |

## 2. Luồng chương trình (cả menu phụ)

1. Khởi tạo `shows = make_shows()` (5 suất mẫu theo thứ tự nhập).
2. Lặp vô hạn cho tới khi chọn `4`:
   - In menu chính bằng `show_menu()`.
   - Đọc `choice = input("Chọn chức năng (1-4): ").strip()`.
   - Nếu `choice == "1"` (Xem suất chiếu):
     - In menu phụ: `1. Theo giờ chiếu`, `2. Theo ghế trống`.
     - Đọc `sort_choice = input("Xếp theo (1-2): ").strip()`.
     - Nếu `sort_choice == "1"` → `mode = "gio"`; nếu `"2"` → `mode = "ghe"`; ngược lại in `Lựa chọn không hợp lệ, vui lòng nhập 1 hoặc 2.` rồi quay lại menu chính.
     - Gọi `sorted_list, passes = sort_shows(shows, mode)` (không sửa `shows`).
     - Duyệt `sorted_list` và in từng suất (0 ghế → `Hết vé`), sau đó in `(xếp xong sau <passes> lượt)`.
   - Nếu `choice == "2"` (Thêm suất chiếu):
     - Nhập lần lượt mã suất, tên phim, giờ chiếu, số ghế trống.
     - Gọi `add_show(...)` trong khối `try/except ValueError`: hợp lệ in `Đã thêm suất <mã>`, lỗi in `Lỗi: <thông báo>`.
   - Nếu `choice == "3"` (Đặt vé):
     - Nhập mã suất và số vé.
     - Gọi `book(...)` trong khối `try/except ValueError`: hợp lệ in `Đặt vé thành công. Còn <k> ghế`, lỗi in `Lỗi: <thông báo>`.
   - Nếu `choice == "4"`: in `Tạm biệt!` và `break`.
   - Ngược lại: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.`.

## 3. Hàm so sánh cho hai cách xếp

Mỗi suất có dạng `[mã, tên_phim, giờ, ghế]`, quy ước hàm `_comes_before(a, b, mode)` trả về `True` khi suất `a` phải đứng trước suất `b`:

- **Theo giờ chiếu (`mode == "gio"`):** giờ tăng dần; cùng giờ thì mã tăng dần (không phân biệt hoa/thường). Vì giờ đã chuẩn hóa dạng `HH:MM` 24 giờ (`08:00` đến `23:59`), so sánh chuỗi cho kết quả đúng theo thời gian:
  ```python
  a[2] < b[2] or (a[2] == b[2] and a[0].upper() < b[0].upper())
  ```
- **Theo ghế trống (`mode == "ghe"`):** số ghế trống giảm dần; cùng số ghế thì mã tăng dần (không phân biệt hoa/thường):
  ```python
  a[3] > b[3] or (a[3] == b[3] and a[0].upper() < b[0].upper())
  ```

Trong Bubble sort, khi xét cặp kề nhau `(result[j], result[j + 1])`, ta đổi chỗ nếu `_comes_before(result[j + 1], result[j], mode)` là `True`.

## 4. Bubble sort có cờ: giải thuật, lưu đồ, chạy tay

### Giải thuật từng bước

1. Sao chép danh sách để không làm thay đổi lịch gốc: `result = shows[:]`.
2. Đặt `n = len(result)`, `passes = 0`.
3. Lặp `i` từ `0` đến `n - 2` (tối đa `n - 1` lượt; nếu `n <= 1` thì trả về ngay với `passes = 0`):
   - Đặt cờ `swapped = False`.
   - Tăng số lượt đã chạy: `passes += 1`.
   - Lặp `j` từ `0` đến `n - 2 - i`:
     - Nếu `_comes_before(result[j + 1], result[j], mode)` là `True`:
       - Đổi chỗ `result[j]` và `result[j + 1]`.
       - Gán `swapped = True`.
   - Nếu `swapped == False` (cả lượt không có cặp nào đổi chỗ): dừng sớm (`break`).
4. Trả về `(result, passes)`.

### Lưu đồ

```mermaid
flowchart TD
    A(["Bắt đầu: shows, mode"]) --> B["Sao chép result = shows[:]\nn = len(result), passes = 0, i = 0"]
    B --> C{"i < n - 1?"}
    C -- "Không" --> J(["Trả về (result, passes)"])
    C -- "Có" --> D["swapped = False\npasses += 1, j = 0"]
    D --> E{"j < n - 1 - i?"}
    E -- "Có" --> F{"result[j+1] đứng trước result[j]?"}
    F -- "Có" --> G["Đổi chỗ result[j], result[j+1]\nswapped = True"]
    F -- "Không" --> H["j += 1"]
    G --> H
    H --> E
    E -- "Không" --> I{"swapped == False?"}
    I -- "Có" --> J
    I -- "Không" --> K["i += 1"]
    K --> C
```

### Chạy tay xếp theo giờ (`mode = "gio"`) trên 5 suất mẫu

Dữ liệu ban đầu (chỉ ghi `mã(giờ)`):

`[S1(19:30), S2(09:15), S3(14:00), S4(10:45), S5(21:50)]`

| Lượt | `i` | Phạm vi `j` | Các lần so sánh và đổi chỗ | Danh sách cuối lượt | Cờ `swapped` |
|---|---|---|---|---|---|
| 1 | 0 | `0..3` | `j=0`: S1>S2 đổi chỗ; `j=1`: S1>S3 đổi chỗ; `j=2`: S1>S4 đổi chỗ; `j=3`: S1<S5 giữ nguyên | `[S2(09:15), S3(14:00), S4(10:45), S1(19:30), S5(21:50)]` | `True` |
| 2 | 1 | `0..2` | `j=0`: S2<S3 giữ nguyên; `j=1`: S3>S4 đổi chỗ; `j=2`: S3<S1 giữ nguyên | `[S2(09:15), S4(10:45), S3(14:00), S1(19:30), S5(21:50)]` | `True` |
| 3 | 2 | `0..1` | `j=0`: S2<S4 giữ nguyên; `j=1`: S4<S3 giữ nguyên | `[S2(09:15), S4(10:45), S3(14:00), S1(19:30), S5(21:50)]` | `False` → **dừng** |

Kết quả: `[S2, S4, S3, S1, S5]`, số lượt chạy: **3 lượt**.

**Vì sao lượt 3 không đổi chỗ mà vẫn phải chạy?**  
Ở cuối lượt 2, thuật toán **có đổi chỗ** cặp `(S3, S4)` nên cờ `swapped = True`. Thuật toán chưa thể chắc chắn phần còn lại của danh sách (`[S2, S4, S3]`) đã hoàn toàn đúng thứ tự cho tới khi chạy thêm một lượt quét kiểm tra. Ở lượt 3, mọi cặp kề nhau trong phần chưa khóa đều đã đúng thứ tự nên `swapped` giữ nguyên `False` — lúc đó thuật toán mới khẳng định danh sách đã xếp xong và dừng sớm (không cần chạy lượt 4).
