"""Chương trình menu dòng lệnh danh sách chờ nâng hạng Vietnam Airlines. Chạy: python main.py"""
from nang_hang import make_waitlist, add_passenger, priority_list, upgrade


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VIETNAM AIRLINES - CHỜ NÂNG HẠNG VN220 =====")
    print("1. Xem danh sách ưu tiên")
    print("2. Thêm hành khách chờ")
    print("3. Cấp ghế Thương gia")
    print("4. Thoát")


def show_rows(rows):
    """Có sẵn. In từng dòng "1. VN1003 Chi | Bạch kim | 150000 điểm | 07:20"."""
    for k, (code, name, tier, points, time) in enumerate(rows, 1):
        print("%d. %s %s | %s | %d điểm | %s" % (k, code, name, tier, points, time))


def main():
    """Vòng lặp menu: đọc lựa chọn 1-4; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    waitlist = make_waitlist()   # theo thứ tự đăng ký chờ, không bị xếp lại
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-4): ").strip()
            if choice == "1":
                rows = priority_list(waitlist)
                if rows:
                    show_rows(rows)
                else:
                    print("Danh sách chờ đang trống")
            elif choice == "2":
                code = input("Mã hành khách: ")
                name = input("Tên: ")
                tier_text = input("Hạng thẻ: ")
                points_text = input("Điểm tích lũy: ")
                time_text = input("Giờ check-in (HH:MM): ")
                print("Đã thêm %s" % add_passenger(waitlist, code, name, tier_text, points_text, time_text))
            elif choice == "3":
                upgraded = upgrade(waitlist, input("Số ghế trống: "))
                print("Được nâng hạng:")
                show_rows(upgraded)
                print("Còn %d hành khách chờ" % len(waitlist))
            elif choice == "4":
                print("Tạm biệt!")
                break
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.")
        except ValueError as error:
            print("Lỗi: %s" % error)
        except EOFError:
            break  # hết dữ liệu nhập thì thoát, không báo lỗi


if __name__ == "__main__":
    main()
