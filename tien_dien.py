"""Module nghiệp vụ EVN Neighborhood Billing.

Mỗi hộ là [mã khách hàng, tên chủ hộ, chỉ số cũ, chỉ số mới].
Các hàm nghiệp vụ không gọi input()/print(); bill, breakdown, total_bill,
top_user viết bằng đệ quy, không vòng lặp và không làm đổi dữ liệu.
"""

# Bảng giá bậc thang (số kWh của bậc, đơn giá); None = không giới hạn.
TIERS = [(50, 1893), (50, 1956), (100, 2271), (100, 2860), (100, 3197), (None, 3302)]

LOI_MA = "Lỗi: Không tìm thấy mã khách hàng."
LOI_SO = "Lỗi: Chỉ số mới phải là số nguyên không âm."
LOI_NHO_HON = "Lỗi: Chỉ số mới không được nhỏ hơn chỉ số cũ."
KHONG_DUNG = "Tháng này không dùng điện."


# ---------- Dữ liệu mẫu (có sẵn) ----------
def make_customers():
    """Trả về 4 hộ PE001 đến PE004: [mã, tên, chỉ số cũ, chỉ số mới]."""
    return [
        ["PE001", "Nguyễn Văn Hòa", 1200, 1430],   # 230 kWh
        ["PE002", "Trần Thị Lan", 500, 540],       # 40 kWh
        ["PE003", "Lê Minh Tâm", 800, 1200],       # 400 kWh
        ["PE004", "Đỗ Khánh Vy", 300, 300],        # 0 kWh
    ]


# ---------- Tính tiền ----------
def usage(customer):
    """Điện tiêu thụ (kWh) = chỉ số mới - chỉ số cũ."""
    return customer[3] - customer[2]


def bill(kwh, tiers):
    """Tiền điện bậc thang cho kwh, dùng các bậc trong tiers.

    Cơ sở: kwh <= 0 hoặc hết bậc -> 0; hoặc bậc hiện tại đủ chứa phần còn lại.
    Bước: tính trọn bậc đầu rồi đệ quy phần còn lại với các bậc sau.
    """
    if kwh <= 0 or tiers == []:
        return 0
    gioi_han, don_gia = tiers[0]
    if gioi_han is None or kwh <= gioi_han:
        return kwh * don_gia
    return gioi_han * don_gia + bill(kwh - gioi_han, tiers[1:])


def breakdown(kwh, tiers, index=1):
    """Chi tiết từng bậc: danh sách (số bậc, kWh trong bậc, tiền). 0 kWh -> []."""
    if kwh <= 0 or tiers == []:
        return []
    gioi_han, don_gia = tiers[0]
    if gioi_han is None or kwh <= gioi_han:
        return [(index, kwh, kwh * don_gia)]
    dong_dau = (index, gioi_han, gioi_han * don_gia)
    return [dong_dau] + breakdown(kwh - gioi_han, tiers[1:], index + 1)


def total_bill(customers, tiers=TIERS):
    """Tổng tiền cả tổ. Chia đôi danh sách -> độ sâu đệ quy O(log n), 2.000 hộ vẫn an toàn."""
    if customers == []:
        return 0
    if len(customers) == 1:
        return bill(usage(customers[0]), tiers)
    giua = len(customers) // 2
    return total_bill(customers[:giua], tiers) + total_bill(customers[giua:], tiers)


def top_user(customers):
    """Hộ dùng nhiều điện nhất (không dùng max()); bằng nhau lấy hộ đứng trước.

    Rỗng -> None. Chia đôi, nửa trái thắng khi bằng nhau.
    """
    if customers == []:
        return None
    if len(customers) == 1:
        return customers[0]
    giua = len(customers) // 2
    ben_trai = top_user(customers[:giua])
    ben_phai = top_user(customers[giua:])
    if usage(ben_trai) >= usage(ben_phai):
        return ben_trai
    return ben_phai


# ---------- Tra cứu, ghi chỉ số ----------
def find_customer(customers, code):
    """Đệ quy: hộ có mã code (so khớp sau khi bỏ khoảng trắng, đổi HOA), không có -> None."""
    if customers == []:
        return None
    if customers[0][0] == code.strip().upper():
        return customers[0]
    return find_customer(customers[1:], code)


def is_non_negative_int(text):
    """True nếu text (đã strip) chỉ gồm chữ số 0-9 và không rỗng."""
    if text == "":
        return False
    return all_digits(text)


def all_digits(text):
    """Đệ quy: mọi ký tự đều là chữ số 0-9."""
    if text == "":
        return True
    return text[0] in "0123456789" and all_digits(text[1:])


def format_money(amount):
    """505350 -> '505.350đ'."""
    return format(amount, ",").replace(",", ".") + "đ"


def update_reading(customers, code, new_reading_text):
    """Ghi chỉ số mới cho một hộ; trả về thông báo.

    Thành công : "Đã ghi <mã>: <kWh> kWh, <tiền>."
    Mã không có: "Lỗi: Không tìm thấy mã khách hàng."
    Chỉ số sai : "Lỗi: Chỉ số mới phải là số nguyên không âm."
    Nhỏ hơn cũ : "Lỗi: Chỉ số mới không được nhỏ hơn chỉ số cũ."
    Khi lỗi, dữ liệu giữ nguyên.
    """
    khach = find_customer(customers, code)
    if khach is None:
        return LOI_MA
    so_text = new_reading_text.strip()
    if not is_non_negative_int(so_text):
        return LOI_SO
    chi_so_moi = int(so_text)
    if chi_so_moi < khach[2]:
        return LOI_NHO_HON
    khach[3] = chi_so_moi
    kwh = usage(khach)
    return "Đã ghi " + khach[0] + ": " + str(kwh) + " kWh, " + format_money(bill(kwh, TIERS)) + "."


# ---------- Định dạng hiển thị ----------
def format_customer(customer):
    """'PE001 | Nguyễn Văn Hòa | 230 kWh | 505.350đ'."""
    kwh = usage(customer)
    return (customer[0] + " | " + customer[1] + " | " + str(kwh) + " kWh | "
            + format_money(bill(kwh, TIERS)))


def format_all(customers):
    """Đệ quy: danh sách dòng cho mọi hộ."""
    if customers == []:
        return []
    return [format_customer(customers[0])] + format_all(customers[1:])


def format_breakdown(rows):
    """Đệ quy: 'Bậc 1: 50 kWh = 94.650đ' cho từng dòng."""
    if rows == []:
        return []
    bac, kwh, tien = rows[0]
    dong = "Bậc " + str(bac) + ": " + str(kwh) + " kWh = " + format_money(tien)
    return [dong] + format_breakdown(rows[1:])


def detail_lines(customers, code):
    """Dòng kết quả cho chức năng 'chi tiết bậc của một hộ'."""
    khach = find_customer(customers, code)
    if khach is None:
        return [LOI_MA]
    rows = breakdown(usage(khach), TIERS)
    if rows == []:
        return [KHONG_DUNG]
    return format_breakdown(rows)
