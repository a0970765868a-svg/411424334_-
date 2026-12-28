
import json
import os
import re
import math

from datetime import datetime, timedelta


# Hash Table：儲存停車資料
parking_data = {}

# 停車場容量
PARKING_CAPACITY = 15

# JSON 檔案位置（與 parking.py 放在同一個資料夾）
DATA_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "parking_data.json"
)


# 儲存停車資料
def save_parking_data():

    data = {}

    for plate, entry_time in parking_data.items():
        data[plate] = entry_time.isoformat()

    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)


# 載入停車資料
def load_parking_data():

    global parking_data

    if not os.path.exists(DATA_FILE):
        parking_data = {}
        return

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        parking_data = {
            plate: datetime.fromisoformat(entry_time)
            for plate, entry_time in data.items()
        }

    except (json.JSONDecodeError, ValueError, TypeError):
        parking_data = {}
        print("停車資料讀取失敗，請檢查 parking_data.json")


# 車牌格式驗證
def is_valid_plate(plate):

    return bool(
        re.fullmatch(r"[A-Z]{3}-\d{4}", plate.upper())
    )


# 判斷平日或假日
def get_day_type(date=None):

    if date is None:
        date = datetime.now()

    if date.weekday() >= 5:
        return "假日"

    return "平日"


# 車輛進場
def enter_vehicle(plate):

    plate = plate.upper()

    if not is_valid_plate(plate):
        return False, "車牌格式錯誤！請輸入 ABC-1234 格式。"

    if plate in parking_data:
        return False, "此車輛已經在停車場內！"

    if len(parking_data) >= PARKING_CAPACITY:
        return False, "車位已滿！"

    entry_time = datetime.now()

    parking_data[plate] = entry_time

    # 進場後立即儲存
    save_parking_data()

    return True, entry_time


# 計算停車費
def calculate_fee(entry_time, exit_time):

    total_fee = 0

    current_day = entry_time.date()

    while current_day <= exit_time.date():

        day_start = datetime.combine(
            current_day,
            datetime.min.time()
        )

        day_end = day_start + timedelta(days=1)

        start = max(entry_time, day_start)
        end = min(exit_time, day_end)

        if end > start:

            day_type = get_day_type(day_start)

            if day_type == "平日":
                rate = 30
                daily_limit = 120
            else:
                rate = 40
                daily_limit = 400

            seconds = (end - start).total_seconds()

            hours = math.ceil(seconds / 3600)

            daily_fee = min(
                hours * rate,
                daily_limit
            )

            total_fee += daily_fee

        current_day += timedelta(days=1)

    return total_fee


# 車輛出場
def exit_vehicle(plate):

    plate = plate.upper()

    if plate not in parking_data:
        return None

    entry_time = parking_data[plate]
    exit_time = datetime.now()

    # 計算停車時間
    seconds = (exit_time - entry_time).total_seconds()

    minutes = max(1, math.ceil(seconds / 60))

    # 計算每日上限停車費
    fee = calculate_fee(entry_time, exit_time)

    # 刪除已出場車輛
    del parking_data[plate]

    # 出場後立即更新儲存資料
    save_parking_data()

    return {
        "entry_time": entry_time,
        "exit_time": exit_time,
        "minutes": minutes,
        "fee": fee
    }


# 查詢車輛是否在場
def find_vehicle(plate):

    plate = plate.upper()

    if not is_valid_plate(plate):
        return "格式錯誤"

    if plate in parking_data:
        return parking_data[plate]

    return None


# 查詢目前停車車輛
def get_parking_data():

    return parking_data


# 程式啟動時自動載入資料
load_parking_data()
