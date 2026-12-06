"""Kiểm tra tự động: python kiem_tra.py (6 mục)."""

import copy
import os
import subprocess
import sys

import tien_dien as td

ket_qua = []


def kiem(ten, dieu_kien):
    ket_qua.append(bool(dieu_kien))
    print(("ĐẠT  " if dieu_kien else "LỖI  ") + ten)


# 1. bill: ranh giới bậc
kiem("1. bill (ranh giới bậc)",
     td.bill(0, td.TIERS) == 0 and td.bill(50, td.TIERS) == 94650
     and td.bill(51, td.TIERS) == 94650 + 1956 and td.bill(230, td.TIERS) == 505350
     and td.bill(40, td.TIERS) == 75720 and td.bill(400, td.TIERS) == 1025250
     and td.bill(401, td.TIERS) == 1025250 + 3302 and td.bill(1000, td.TIERS) == 1025250 + 600 * 3302)

# 2. breakdown
kiem("2. breakdown",
     td.breakdown(230, td.TIERS) == [(1, 50, 94650), (2, 50, 97800), (3, 100, 227100), (4, 30, 85800)]
     and td.breakdown(0, td.TIERS) == [] and td.breakdown(50, td.TIERS) == [(1, 50, 94650)]
     and td.breakdown(450, td.TIERS)[-1] == (6, 50, 165100))

# 3. total_bill, top_user (và không đổi dữ liệu)
ds = td.make_customers()
goc = copy.deepcopy(ds)
hoa_dong = [["A", "a", 0, 10], ["B", "b", 0, 30], ["C", "c", 0, 30]]
kiem("3. total_bill, top_user",
     td.total_bill(ds) == 1606320 and td.top_user(ds)[0] == "PE003" and ds == goc
     and td.top_user(hoa_dong)[0] == "B" and td.top_user([]) is None and td.total_bill([]) == 0)

# 4. update_reading: thành công và các lỗi (dữ liệu giữ nguyên)
m_ok = td.update_reading(ds, " pe002 ", "560")
sau_ok = copy.deepcopy(ds)
loi = [td.update_reading(ds, "XX", "5"), td.update_reading(ds, "PE001", "abc"),
       td.update_reading(ds, "PE001", "-5"), td.update_reading(ds, "PE001", "12.5"),
       td.update_reading(ds, "PE001", ""), td.update_reading(ds, "PE001", "100")]
kiem("4. update_reading",
     m_ok == "Đã ghi PE002: 60 kWh, 114.210đ." and loi[0] == td.LOI_MA
     and loi[1:5] == [td.LOI_SO] * 4 and loi[5] == td.LOI_NHO_HON and ds == sau_ok)

# 5. 2.000 hộ không bị tràn đệ quy
lon = [["P%d" % i, "h", 0, i % 500] for i in range(2000)]
try:
    tong_lon = td.total_bill(lon)
    top_lon = td.top_user(lon)
    ok_lon = top_lon[0] == "P499" and tong_lon > 0
except RecursionError:
    ok_lon = False
kiem("5. 2.000 hộ", ok_lon)

# 6. chạy main.py
dau_vao = "\n".join(["1", "1", "1", "2", "pe004", "1", "2", "pe001", "1", "9", "x", "2", "PE001", "abc",
                     "2", "PE001", "100", "2", "PE004", "310", "3", "4", "7", "5"]) + "\n"
thu_muc = os.path.dirname(os.path.abspath(__file__))
ra = subprocess.run([sys.executable, "main.py"], input=dau_vao, capture_output=True, text=True,
                    encoding="utf-8", cwd=thu_muc).stdout
kiem("6. chạy main.py",
     "PE001 | Nguyễn Văn Hòa | 230 kWh | 505.350đ" in ra
     and "PE004 | Đỗ Khánh Vy | 0 kWh | 0đ" in ra
     and "Tháng này không dùng điện." in ra
     and "Bậc 4: 30 kWh = 85.800đ" in ra
     and "Lựa chọn không hợp lệ." in ra
     and "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5." in ra
     and td.LOI_SO in ra and td.LOI_NHO_HON in ra
     and "Đã ghi PE004: 10 kWh, 18.930đ." in ra
     and "Tổng tiền cả tổ: " in ra and "Hộ dùng nhiều điện nhất: PE003" in ra)

print("Đạt %d/6 mục." % sum(ket_qua))
