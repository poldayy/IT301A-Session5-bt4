# PHÂN TÍCH VÀ THIẾT KẾ — EVN Neighborhood Billing CLI

## 1. Input / Output từng chức năng

| Chức năng | Input | Output (trường hợp thường) | Bẫy |
|---|---|---|---|
| 1.1 Xem mọi hộ | không | `PE001 \| Nguyễn Văn Hòa \| 230 kWh \| 505.350đ` mỗi hộ một dòng | Hộ 0 kWh → `PE004 \| Đỗ Khánh Vy \| 0 kWh \| 0đ` (Bẫy 2) |
| 1.2 Chi tiết bậc một hộ | mã khách hàng (không phân biệt hoa/thường, bỏ khoảng trắng) | `Bậc 1: 50 kWh = 94.650đ` … | 0 kWh → `Tháng này không dùng điện.`; mã không có → `Lỗi: Không tìm thấy mã khách hàng.` |
| 2 Ghi chỉ số mới | mã, chỉ số mới | `Đã ghi PE001: 250 kWh, 562.550đ.` | Bẫy 3: mã không có → `Lỗi: Không tìm thấy mã khách hàng.`; không phải số nguyên không âm (chữ, số âm, số thập phân, rỗng) → `Lỗi: Chỉ số mới phải là số nguyên không âm.`; nhỏ hơn chỉ số cũ → `Lỗi: Chỉ số mới không được nhỏ hơn chỉ số cũ.` Khi lỗi dữ liệu giữ nguyên |
| 3 Tổng tiền cả tổ | không | `Tổng tiền cả tổ: 1.606.320đ` | Danh sách rỗng → 0đ |
| 4 Hộ dùng nhiều điện nhất | không | `Hộ dùng nhiều điện nhất: PE003 \| Lê Minh Tâm \| 400 kWh \| 1.025.250đ` | Bằng nhau → hộ đứng trước |
| 5 Thoát | không | `Tạm biệt!` | — |
| Menu | số | — | Bẫy 4: menu chính sai → `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`; menu phụ sai → `Lựa chọn không hợp lệ.` |

Bẫy 1 (ranh giới bậc): 50 kWh → chỉ bậc 1 (94.650đ); 51 kWh → thêm 1 kWh bậc 2 (+1.956đ); trên 400 kWh → phần vượt dùng bậc cuối (giới hạn `None`), ví dụ 401 kWh = 1.025.250 + 3.302 = 1.028.552đ.

### Luồng chương trình
```
customers = make_customers()
lặp:
    in menu; đọc lựa chọn
    1 -> menu phụ: 1 -> format_all ; 2 -> detail_lines(mã)
    2 -> update_reading(customers, mã, chỉ số)
    3 -> total_bill(customers)
    4 -> top_user(customers)
    5 -> thoát
    khác -> báo lỗi menu
mọi thao tác nằm trong try/except: lỗi bất ngờ chỉ in thông báo, không dừng
```
Hàm nghiệp vụ trong `tien_dien.py` không `input()`/`print()`; chỉ `main.py` vào/ra. Chỉ `update_reading` được sửa dữ liệu (đúng một ô chỉ số mới, và chỉ khi hợp lệ); `bill`, `breakdown`, `total_bill`, `top_user` không đổi dữ liệu.

## 2. Các hàm đệ quy

### `bill(kwh, tiers)`
- **Cơ sở:** `kwh <= 0` hoặc hết bậc → 0; hoặc bậc hiện tại không giới hạn (`None`) / đủ chứa `kwh` → `kwh × đơn giá`.
- **Bước đệ quy:** tính trọn bậc đầu `giới hạn × đơn giá`, cộng `bill(kwh − giới hạn, tiers[1:])`.
- **Vì sao dừng:** mỗi tầng bỏ một bậc (danh sách bậc ngắn đi), và bậc cuối có giới hạn `None` nên luôn chạm cơ sở.

### `breakdown(kwh, tiers, index=1)`
- **Cơ sở:** `kwh <= 0` hoặc hết bậc → `[]`; bậc hiện tại đủ chứa → `[(index, kwh, tiền)]`.
- **Bước:** `[(index, giới hạn, giới hạn × giá)] + breakdown(kwh − giới hạn, tiers[1:], index + 1)`.
- **Vì sao dừng:** như `bill`.

### `total_bill(customers)`
- **Cơ sở:** danh sách rỗng → 0; một hộ → `bill(kWh của hộ)`.
- **Bước:** chia đôi danh sách, tổng = `total_bill(nửa trái) + total_bill(nửa phải)`.
- **Vì sao dừng:** mỗi lần danh sách nhỏ đi một nửa cho đến khi còn 1 phần tử.

### `top_user(customers)`
- **Cơ sở:** rỗng → `None`; một hộ → chính hộ đó.
- **Bước:** chọn hộ tốt nhất mỗi nửa; lấy nửa trái nếu `kWh trái >= kWh phải` → khi bằng nhau luôn lấy hộ đứng trước. Không dùng `max()`.
- **Vì sao dừng:** như `total_bill`.

### Chạy tay `bill(230, TIERS)`

| Tầng | kwh còn lại | Bậc (giới hạn, giá) | Xử lý | Tiền của tầng |
|---|---|---|---|---|
| 1 | 230 | (50, 1893) | 230 > 50 → tính trọn 50 kWh, gọi tiếp với 180 | 50 × 1893 = 94.650 |
| 2 | 180 | (50, 1956) | 180 > 50 → tính trọn 50 kWh, gọi tiếp với 130 | 50 × 1956 = 97.800 |
| 3 | 130 | (100, 2271) | 130 > 100 → tính trọn 100 kWh, gọi tiếp với 30 | 100 × 2271 = 227.100 |
| 4 | 30 | (100, 2860) | 30 ≤ 100 → cơ sở, trả về 30 × 2860 | 85.800 |

Cộng ngược lên: 94.650 + 97.800 + 227.100 + 85.800 = **505.350đ**.

## 3. Độ sâu đệ quy
- **`bill`:** phụ thuộc **số bậc**, không phụ thuộc số kWh. Tối đa 6 tầng (số phần tử của `TIERS`) dù dùng 230 hay 1.000.000 kWh, vì bậc cuối không giới hạn nên chặn đệ quy.
- **`total_bill`:** phụ thuộc **số hộ**. Nếu viết kiểu "hộ đầu + phần còn lại" thì độ sâu = số hộ; tổ 2.000 hộ vượt giới hạn mặc định của Python (khoảng 1.000) → `RecursionError`. Vì vậy bài này chia đôi danh sách: độ sâu ≈ log₂(2000) ≈ 11 tầng, 2.000 hộ chạy bình thường (đã kiểm tra trong `kiem_tra.py`, mục 5). Cách khác là tăng `sys.setrecursionlimit`, nhưng chia đôi an toàn hơn.
- **`top_user`:** tương tự `total_bill`, độ sâu ≈ log₂(số hộ).
