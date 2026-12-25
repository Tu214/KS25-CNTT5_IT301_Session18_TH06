# Phân tích và thiết kế: danh sách chờ nâng hạng Vietnam Airlines

## 1. Input / Output

Quy ước: dữ liệu gõ vào là `str`. Mỗi hành khách là tuple `(mã, tên, hạng thẻ, điểm, giờ check-in)`. Mã được `strip()` và `upper()`; hạng thẻ không phân biệt hoa thường, gộp khoảng trắng thừa và lưu đúng tên trong `TIERS`. Lỗi dữ liệu được bắt trong `main` và in ra dạng `Lỗi: <thông báo>`, chương trình không dừng và danh sách không đổi.

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem danh sách ưu tiên | không có | Các dòng `1. VN1003 Chi \| Bạch kim \| 150000 điểm \| 07:20`, ... theo thứ tự ưu tiên | Danh sách chờ rỗng: `Danh sách chờ đang trống`. Bẫy 4: chỉ xem nên danh sách chờ gốc không đổi thứ tự. Bẫy 2: `VN1004` và `VN1002` cùng Vàng, cùng 88000 điểm thì check-in 06:30 trước 06:55; cùng cả giờ thì mã nhỏ trước |
| 2. Thêm hành khách chờ | mã, tên, hạng thẻ, điểm, giờ (đều str) | `Đã thêm VN1008` | Kiểm tra theo thứ tự và dừng ở lỗi đầu tiên: (1) `Lỗi: Mã hành khách phải có dạng VN và 4 chữ số`; (2) `Lỗi: Hành khách đã trong danh sách chờ: VN1002`; (3) `Lỗi: Tên hành khách không được để trống` (rỗng hoặc toàn khoảng trắng); (4) `Lỗi: Hạng thẻ phải là một trong: Bạch kim, Vàng, Titan, Bạc, Thường`; (5) `Lỗi: Điểm tích lũy phải là số nguyên từ 0 đến 10000000` (âm, thập phân, chữ, quá 10.000.000); (6) `Lỗi: Giờ check-in phải có dạng HH:MM` (ví dụ `24:00`, `6:5`). Lỗi không làm đổi danh sách |
| 3. Cấp ghế Thương gia | số ghế trống k (str) | `Được nâng hạng:`, các dòng của k người đầu danh sách ưu tiên, rồi `Còn 6 hành khách chờ` | Bẫy 4: danh sách chờ rỗng: `Lỗi: Danh sách chờ đang trống` (kiểm tra trước số ghế). Số ghế `0`, lớn hơn số người chờ, chữ, rỗng: `Lỗi: Số ghế phải từ 1 đến <n>` với n là số người đang chờ. Người còn lại giữ thứ tự đăng ký |
| 4. Thoát | không có | `Tạm biệt!` | Menu nhập khác 1 đến 4: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` |

Bẫy 5 (chuyến lớn): 30.000 hành khách xếp xong trong 2 giây (đo được khoảng 0,03 giây trên máy soạn bài) và không dùng `list.sort()`.

## 2. Luồng chương trình

```plaintext
main():
    waitlist = make_waitlist()                  # theo thứ tự đăng ký chờ, KHÔNG bị xếp lại
    lặp mãi:
        in menu; đọc choice
        thử:
            "1": rows = priority_list(waitlist); in từng dòng (hoặc "Danh sách chờ đang trống")
            "2": đọc mã, tên, hạng thẻ, điểm, giờ; in "Đã thêm <mã>" sau khi add_passenger thành công
            "3": upgraded = upgrade(waitlist, đọc số ghế)
                 in "Được nâng hạng:", từng dòng của upgraded, rồi "Còn <len(waitlist)> hành khách chờ"
            "4": in "Tạm biệt!", thoát vòng lặp
            khác: in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4."
        bắt ValueError: in "Lỗi: <thông báo>"        # chương trình không dừng
        bắt EOFError: thoát vòng lặp

priority_list(waitlist):
    trả sorted(waitlist, key = (TIER_RANK[hạng], -điểm, giờ, mã))

upgrade(waitlist, seats_text):
    nếu waitlist rỗng: báo "Danh sách chờ đang trống"
    k = số nguyên từ 1 đến len(waitlist), sai thì báo "Số ghế phải từ 1 đến <n>"
    chosen = k phần tử đầu của priority_list(waitlist)
    waitlist[:] = những người không thuộc chosen (giữ thứ tự đăng ký)
    trả chosen
```

Các hàm nghiệp vụ không gọi `input()`, `print()`; `priority_list` dùng đúng một lần `sorted` với khóa tuple, không dùng `reverse` và không dùng `list.sort()`.

## 3. Khóa tuple, chạy tay

Khóa của mỗi hành khách: `(TIER_RANK[hạng], -điểm, giờ, mã)`. Cả bốn thành phần cùng sắp **tăng dần** và kết quả là thứ tự ưu tiên:

- `TIER_RANK[hạng]`: Bạch kim = 0, Vàng = 1, Titan = 2, Bạc = 3, Thường = 4, nên số nhỏ là hạng cao (đứng trước).
- `-điểm`: điểm cao phải đứng trước nên đổi dấu, điểm lớn thành số âm nhỏ hơn.
- `giờ`: chuỗi `HH:MM` có số 0 đứng đầu nên so chuỗi cũng là so thời gian; check-in sớm là chuỗi nhỏ hơn nên đứng trước.
- `mã`: cùng cả ba tiêu chí trên thì mã nhỏ trước.

Python so hai tuple **từ trái sang phải**, chỉ so thành phần kế tiếp khi thành phần hiện tại bằng nhau. Vì vậy hạng thẻ là tiêu chí chính, điểm chỉ quyết định trong cùng hạng, giờ chỉ quyết định khi cùng hạng và cùng điểm, mã chỉ quyết định khi cả ba bằng nhau.

Chạy tay trên 7 hành khách mẫu:

| Mã | Hạng, điểm, giờ | Khóa `(rank, -điểm, giờ, mã)` |
|---|---|---|
| VN1001 | Bạc, 52000, 06:40 | (3, -52000, '06:40', 'VN1001') |
| VN1002 | Vàng, 88000, 06:55 | (1, -88000, '06:55', 'VN1002') |
| VN1003 | Bạch kim, 150000, 07:20 | (0, -150000, '07:20', 'VN1003') |
| VN1004 | Vàng, 88000, 06:30 | (1, -88000, '06:30', 'VN1004') |
| VN1005 | Titan, 61000, 06:10 | (2, -61000, '06:10', 'VN1005') |
| VN1006 | Thường, 0, 06:05 | (4, 0, '06:05', 'VN1006') |
| VN1007 | Vàng, 120000, 07:05 | (1, -120000, '07:05', 'VN1007') |

Xếp tăng dần theo khóa: `VN1003` (rank 0) đứng đầu; rank 1 có ba người: `-120000` (VN1007) nhỏ nhất, rồi hai người cùng `-88000` phân biệt bằng giờ `06:30` (VN1004) trước `06:55` (VN1002); rồi `VN1005` (rank 2), `VN1001` (rank 3), `VN1006` (rank 4).

Kết quả: `VN1003, VN1007, VN1004, VN1002, VN1005, VN1001, VN1006`, đúng với màn hình mẫu.

## 4. Hai cách làm sai và kết quả sai

**Cách sai 1: so tên hạng thẻ như một chuỗi**, khóa `(hạng, -điểm, giờ, mã)` với `hạng` là chuỗi. Python so chuỗi theo thứ tự ký tự, nên thứ tự các tên hạng là `Bạc` < `Bạch kim` < `Thường` < `Titan` < `Vàng`. Kết quả trên 7 hành khách mẫu:

`VN1001 (Bạc), VN1003 (Bạch kim), VN1006 (Thường), VN1005 (Titan), VN1007, VN1004, VN1002 (Vàng)`

Sai ở chỗ: `Bạc` (hạng thấp thứ 4) đứng trên `Bạch kim` (hạng cao nhất); `Thường` (hạng thấp nhất) đứng trên `Vàng` và `Titan`; khách Vàng 120.000 điểm bị đẩy xuống cuối. Cần tra `TIER_RANK` để có số thứ tự ưu tiên thật.

**Cách sai 2: khóa `(-rank, điểm, giờ, mã)` kèm `reverse=True`.** Cách này làm hạng và điểm đúng (đảo của số lớn nhất thành đứng trước) nhưng `reverse=True` đảo **cả các tiêu chí vốn phải tăng dần**: giờ check-in và mã. Kết quả trên 7 hành khách mẫu:

`VN1003, VN1007, VN1002, VN1004, VN1005, VN1001, VN1006`

Sai ở chỗ: `VN1002` (check-in 06:55) đứng trước `VN1004` (06:30), ngược với quy định check-in sớm trước. Tương tự hai hành khách cùng hạng, cùng điểm, cùng giờ là `VN0002` và `VN0001` ra `VN0002, VN0001` (mã lớn trước), ngược quy định mã nhỏ trước. Cách đúng là không dùng `reverse`, mà chỉ đổi dấu của đúng tiêu chí cần giảm dần (điểm).

## 5. Big-O

n là số hành khách chờ, k là số ghế được cấp.

| Hàm | Big-O thời gian | Lý do |
|---|---|---|
| `priority_list` | **O(n log n)** | Tạo khóa cho mỗi hành khách tốn O(1) (một lần tra `TIER_RANK`, đổi dấu, lấy phần tử), n khóa là O(n); `sorted` (Timsort) so sánh O(n log n) lần, mỗi lần so hai tuple khóa tối đa 4 thành phần tốn O(1). Bộ nhớ thêm O(n) cho list mới |
| `upgrade` | **O(n log n)** | Gọi `priority_list` O(n log n); lấy k phần tử đầu O(k); dựng tập mã của k người rồi lọc waitlist một lần O(n) (tra tập O(1)). Tổng O(n log n) vì n log n lớn hơn k và n |

Tra `TIER_RANK[hạng]` là **O(1)**: `TIER_RANK` là `dict`, cài bằng bảng băm; tra khóa tính giá trị băm của chuỗi tên hạng rồi nhảy thẳng tới ô chứa nó, không duyệt từng hạng nên thời gian không phụ thuộc số hạng thẻ (O(1) trung bình). Nếu thay bằng `TIERS.index(hạng)` thì phải duyệt tuần tự, O(số hạng thẻ).
