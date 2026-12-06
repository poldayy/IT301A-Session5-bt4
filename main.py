"""Chương trình menu EVN Neighborhood Billing CLI."""

import tien_dien

MENU = """===== EVN HÀ NỘI - TIỀN ĐIỆN TỔ DÂN PHỐ 12 =====
1. Xem tiền điện
2. Ghi chỉ số mới
3. Tổng tiền cả tổ
4. Hộ dùng nhiều điện nhất
5. Thoát"""


def chuc_nang_xem(customers):
    """Menu phụ: 1 mọi hộ, 2 chi tiết bậc của một hộ."""
    print("1. Tất cả các hộ  2. Chi tiết bậc của một hộ")
    chon = input("Chọn cách xem: ").strip()
    if chon == "1":
        print("\n".join(tien_dien.format_all(customers)))
    elif chon == "2":
        ma = input("Mã khách hàng: ")
        print("\n".join(tien_dien.detail_lines(customers, ma)))
    else:
        print("Lựa chọn không hợp lệ.")


def chuc_nang_ghi(customers):
    """Ghi chỉ số mới."""
    ma = input("Mã khách hàng: ")
    chi_so = input("Chỉ số mới: ")
    print(tien_dien.update_reading(customers, ma, chi_so))


def chuc_nang_tong(customers):
    """Tổng tiền cả tổ."""
    print("Tổng tiền cả tổ: " + tien_dien.format_money(tien_dien.total_bill(customers)))


def chuc_nang_nhieu_nhat(customers):
    """Hộ dùng nhiều điện nhất."""
    khach = tien_dien.top_user(customers)
    if khach is None:
        print("Chưa có hộ nào.")
    else:
        print("Hộ dùng nhiều điện nhất: " + tien_dien.format_customer(khach))


def main():
    customers = tien_dien.make_customers()
    while True:
        print(MENU)
        try:
            chon = input("Chọn chức năng (1-5): ").strip()
            if chon == "1":
                chuc_nang_xem(customers)
            elif chon == "2":
                chuc_nang_ghi(customers)
            elif chon == "3":
                chuc_nang_tong(customers)
            elif chon == "4":
                chuc_nang_nhieu_nhat(customers)
            elif chon == "5":
                print("Tạm biệt!")
                return
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")
        except EOFError:  # hết dữ liệu nhập -> thoát êm
            print()
            return
        except Exception as loi:  # không dừng chương trình vì bất kỳ lỗi nào
            print("Lỗi: không xử lý được dữ liệu (" + type(loi).__name__ + ").")
        print()


if __name__ == "__main__":
    main()
