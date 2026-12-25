"""Danh sách chờ nâng hạng ghế của Vietnam Airlines: xếp ưu tiên theo nhiều tiêu chí bằng một khóa tuple."""

TIERS = ("Bạch kim", "Vàng", "Titan", "Bạc", "Thường")  # thứ tự ưu tiên giảm dần
TIER_RANK = {name: k for k, name in enumerate(TIERS)}    # Bạch kim -> 0, ..., Thường -> 4


def make_waitlist():
    """Có sẵn. Dữ liệu mẫu: list (mã, tên, hạng thẻ, điểm tích lũy, giờ check-in) theo thứ tự đăng ký chờ."""
    return [("VN1001", "An", "Bạc", 52000, "06:40"), ("VN1002", "Bình", "Vàng", 88000, "06:55"),
            ("VN1003", "Chi", "Bạch kim", 150000, "07:20"), ("VN1004", "Dũng", "Vàng", 88000, "06:30"),
            ("VN1005", "Giang", "Titan", 61000, "06:10"), ("VN1006", "Hà", "Thường", 0, "06:05"),
            ("VN1007", "Khánh", "Vàng", 120000, "07:05")]


def check_tier(text):
    """Chuẩn hóa hạng thẻ (không phân biệt hoa thường, bỏ khoảng trắng thừa); trả tên đúng trong TIERS."""
    # Gộp khoảng trắng thừa, đổi chữ thường rồi tra tên chuẩn trong TIERS
    wanted = " ".join(text.split()).lower()
    for tier in TIERS:
        if tier.lower() == wanted:
            return tier
    raise ValueError("Hạng thẻ phải là một trong: " + ", ".join(TIERS))


def add_passenger(waitlist, code, name, tier_text, points_text, time_text):
    """Thêm hành khách vào cuối danh sách chờ; trả mã. Kiểm tra theo thứ tự: mã, trùng mã, tên, hạng, điểm, giờ."""
    clean_code = code.strip().upper()
    if not (len(clean_code) == 6 and clean_code.startswith("VN") and clean_code[2:].isascii() and clean_code[2:].isdigit()):
        raise ValueError("Mã hành khách phải có dạng VN và 4 chữ số")
    for passenger in waitlist:
        if passenger[0] == clean_code:
            raise ValueError("Hành khách đã trong danh sách chờ: %s" % clean_code)
    clean_name = name.strip()
    if clean_name == "":
        raise ValueError("Tên hành khách không được để trống")
    tier = check_tier(tier_text)
    points_text = points_text.strip()
    if not (points_text.isascii() and points_text.isdigit()) or int(points_text) > 10000000:
        raise ValueError("Điểm tích lũy phải là số nguyên từ 0 đến 10000000")
    time = time_text.strip()
    if not (len(time) == 5 and time[2] == ":" and time[:2].isascii() and time[:2].isdigit()
            and time[3:].isascii() and time[3:].isdigit() and int(time[:2]) <= 23 and int(time[3:]) <= 59):
        raise ValueError("Giờ check-in phải có dạng HH:MM")
    # Chỉ thêm khi mọi kiểm tra đã qua, nên lỗi không làm đổi danh sách
    waitlist.append((clean_code, clean_name, tier, int(points_text), time))
    return clean_code


def priority_list(waitlist):
    """List MỚI theo thứ tự ưu tiên: hạng thẻ cao trước, điểm cao trước, check-in sớm trước, mã nhỏ trước.

    Một lần sorted với khóa tuple; hạng thẻ so bằng TIER_RANK, không so chuỗi tên hạng; không sửa waitlist.
    """
    # Khóa (số thứ tự hạng, -điểm, giờ, mã): cả bốn thành phần cùng sắp tăng dần.
    # Điểm cần giảm dần nên đổi dấu; giờ "HH:MM" có số 0 đứng đầu nên so chuỗi đúng thứ tự thời gian
    return sorted(waitlist, key=lambda p: (TIER_RANK[p[2]], -p[3], p[4], p[0]))


def upgrade(waitlist, seats_text):
    """Cấp k ghế hạng Thương gia cho k người đầu danh sách ưu tiên: xóa họ khỏi waitlist, trả list người được cấp."""
    if not waitlist:
        raise ValueError("Danh sách chờ đang trống")
    seats_text = seats_text.strip()
    if not (seats_text.isascii() and seats_text.isdigit()) or not 1 <= int(seats_text) <= len(waitlist):
        raise ValueError("Số ghế phải từ 1 đến %d" % len(waitlist))
    chosen = priority_list(waitlist)[:int(seats_text)]
    chosen_codes = {passenger[0] for passenger in chosen}
    # Sửa tại chỗ waitlist: người còn lại giữ nguyên thứ tự đăng ký
    waitlist[:] = [passenger for passenger in waitlist if passenger[0] not in chosen_codes]
    return chosen
