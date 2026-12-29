"""Lịch suất chiếu Galaxy Cinema: xếp theo giờ hoặc theo ghế trống, thêm suất, đặt vé."""


def make_shows():
    """Có sẵn. Dữ liệu mẫu: list các suất [mã suất, tên phim, giờ HH:MM, số ghế trống]."""
    return [["S1", "Mắt Biếc 2", "19:30", 42], ["S2", "Lật Mặt 8", "09:15", 120], ["S3", "Mắt Biếc 2", "14:00", 5],
            ["S4", "Hoạt hình Tí Hon", "10:45", 0], ["S5", "Lật Mặt 8", "21:50", 42]]


def check_time(text):
    """Giờ dạng HH:MM từ 08:00 đến 23:59; trả chuỗi đã bỏ khoảng trắng."""
    cleaned = text.strip()
    parts = cleaned.split(":")
    if (
        len(parts) != 2
        or len(parts[0]) != 2
        or len(parts[1]) != 2
        or not (parts[0].isascii() and parts[0].isdigit())
        or not (parts[1].isascii() and parts[1].isdigit())
    ):
        raise ValueError("Giờ chiếu phải có dạng HH:MM từ 08:00 đến 23:59")
    hour, minute = int(parts[0]), int(parts[1])
    if not (8 <= hour <= 23 and 0 <= minute <= 59):
        raise ValueError("Giờ chiếu phải có dạng HH:MM từ 08:00 đến 23:59")
    return cleaned


def find_show(shows, code):
    """Suất có mã code (không phân biệt hoa thường); không có thì ValueError."""
    target = code.strip().upper()
    for show in shows:
        if show[0].upper() == target:
            return show
    raise ValueError(f"Không có suất {target}")


def add_show(shows, code, film, time_text, seats_text):
    """Thêm suất; trả mã suất."""
    show_code = code.strip().upper()
    if not show_code or any(show[0].upper() == show_code for show in shows):
        raise ValueError(f"Mã suất trống hoặc đã có: {show_code}")
    film_name = film.strip()
    if not film_name:
        raise ValueError("Tên phim không được để trống")
    show_time = check_time(time_text)
    seats_raw = seats_text.strip()
    if not (seats_raw.isascii() and seats_raw.isdigit()):
        raise ValueError("Số ghế phải là số nguyên từ 0 đến 200")
    seats = int(seats_raw)
    if not (0 <= seats <= 200):
        raise ValueError("Số ghế phải là số nguyên từ 0 đến 200")
    shows.append([show_code, film_name, show_time, seats])
    return show_code


def _comes_before(show_a, show_b, mode):
    """True nếu show_a phải đứng trước show_b theo cách xếp mode."""
    if mode == "gio":
        return show_a[2] < show_b[2] or (
            show_a[2] == show_b[2] and show_a[0].upper() < show_b[0].upper()
        )
    if mode == "ghe":
        return show_a[3] > show_b[3] or (
            show_a[3] == show_b[3] and show_a[0].upper() < show_b[0].upper()
        )
    raise ValueError("Cách xếp không hợp lệ")


def sort_shows(shows, mode):
    """(list MỚI đã xếp, số lượt) bằng Bubble sort có cờ; mode "gio": giờ tăng dần, "ghe": ghế trống giảm dần; cùng khóa theo mã."""
    if mode not in ("gio", "ghe"):
        raise ValueError("Cách xếp không hợp lệ")
    result = shows[:]  # Giữ nguyên thứ tự lịch gốc
    n = len(result)
    passes = 0
    for i in range(n - 1):
        swapped = False
        passes += 1
        for j in range(n - 1 - i):
            if _comes_before(result[j + 1], result[j], mode):
                result[j], result[j + 1] = result[j + 1], result[j]
                swapped = True
        if not swapped:
            break
    return result, passes


def book(shows, code, qty_text):
    """Đặt qty vé (1 đến 10) cho suất code; trả số ghế còn lại."""
    show = find_show(shows, code)
    qty_raw = qty_text.strip()
    if not (qty_raw.isascii() and qty_raw.isdigit()):
        raise ValueError("Số vé phải từ 1 đến 10")
    qty = int(qty_raw)
    if not (1 <= qty <= 10):
        raise ValueError("Số vé phải từ 1 đến 10")
    if qty > show[3]:
        raise ValueError(f"Suất {show[0]} chỉ còn {show[3]} ghế")
    show[3] -= qty
    return show[3]
