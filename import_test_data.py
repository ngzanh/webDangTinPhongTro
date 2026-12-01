
import csv
from pathlib import Path

from django.contrib.auth import get_user_model
from django.db import transaction

from quanly.models import PhongTro


# File CSV nằm trong thư mục data cạnh manage.py
CSV_PATH = Path("data/task2_data.csv")

User = get_user_model()


@transaction.atomic
def import_data():
    users_created = 0
    rooms_created = 0
    rooms_updated = 0

    with open(CSV_PATH, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file, delimiter=';')

        # Chấp nhận cả "username" và "usename"
        for row in reader:
            username = (
                row.get("username")
                or row.get("usename")
                or ""
            ).strip()

            password = (row.get("password") or "").strip()
            phong_id = (row.get("phong_id") or "").strip()
            tieu_de = (row.get("tieu_de") or "").strip()
            gia_thue = (row.get("gia_thue") or "").strip()

            if not all([username, password, phong_id, tieu_de, gia_thue]):
                print(f"Bo qua dong thieu du lieu: {row}")
                continue

            # 1. Tạo tài khoản nếu chưa tồn tại
            user = User.objects.filter(username=username).first()

            if user is None:
                user = User.objects.create_user(
                    username=username,
                    password=password,
                )
                users_created += 1

            # 2. Tạo hoặc cập nhật phòng trọ
            phong_id = int(phong_id)
            gia_thue = int(float(gia_thue))

            room_data = {
                "tieu_de": tieu_de,
                "mo_ta": f"Phong tro kiem thu JMeter: {tieu_de}",
                "gia_thue": gia_thue,
                "dien_tich": 20,
                "khu_vuc": "Dong Da",
                "dia_chi": f"Duong test {phong_id}, Dong Da",
                "so_dien_thoai": f"090{phong_id:07d}",
                "hinh_anh": "",
                "chu_tro": user,
            }

            room, created = PhongTro.objects.update_or_create(
                id=phong_id,
                defaults=room_data,
            )

            if created:
                rooms_created += 1
            else:
                rooms_updated += 1

            print(f"Da xu ly: {username} - {room.tieu_de}")

    print("\n===== KET QUA =====")
    print(f"Tao tai khoan moi: {users_created}")
    print(f"Tao phong moi: {rooms_created}")
    print(f"Cap nhat phong: {rooms_updated}")


if __name__ == "__main__":
    import_data()