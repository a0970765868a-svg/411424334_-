
import tkinter as tk
from tkinter import ttk, messagebox
import random
import string
from datetime import datetime, timedelta
import math

from parking import (
    enter_vehicle,
    exit_vehicle,
    get_parking_data,
    get_day_type,
    is_valid_plate,
    find_vehicle,
    PARKING_CAPACITY
)


# 建立主視窗
window = tk.Tk()
window.title("智慧停車場管理系統")
window.geometry("650x550")


# 隨機產生車牌
def random_plate():

    letters = ''.join(
        random.choices(string.ascii_uppercase, k=3)
    )

    numbers = ''.join(
        random.choices(string.digits, k=4)
    )

    plate = letters + "-" + numbers

    plate_entry.delete(0, tk.END)
    plate_entry.insert(0, plate)


# 計算已停車時間
def calculate_duration(entry_time):

    seconds = int((datetime.now() - entry_time).total_seconds())

    hours = seconds // 3600
    minutes = (seconds % 3600) // 60

    return f"{hours} 小時 {minutes} 分鐘"

# 計算目前預估停車費
def calculate_current_fee(entry_time):

    now = datetime.now()
    total_fee = 0

    current_day = entry_time.date()

    while current_day <= now.date():

        day_start = datetime.combine(
            current_day, datetime.min.time()
        )

        day_end = day_start + timedelta(days=1)

        start = max(entry_time, day_start)
        end = min(now, day_end)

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

            daily_fee = min(hours * rate, daily_limit)

            total_fee += daily_fee

        current_day += timedelta(days=1)

    return total_fee

# 更新停車紀錄表格
def update_table():

    for item in table.get_children():
        table.delete(item)

    data = get_parking_data()

    for plate, entry_time in data.items():

        duration = calculate_duration(entry_time)

        table.insert(
            "",
            tk.END,
            values=(
                plate,
                entry_time.strftime("%Y-%m-%d %H:%M:%S"),
                duration
            )
        )

    # 更新剩餘車位
    remaining = PARKING_CAPACITY - len(data)

    if remaining == 0:
        parking_label.config(
            text="車位已滿",
            fg="red"
        )
    else:
        parking_label.config(
            text=f"剩餘車位：{remaining}",
            fg="green"
        )


# 車輛進場
def car_enter():

    plate = plate_entry.get().strip().upper()

    if not plate:
        messagebox.showwarning("提醒", "請輸入車牌！")
        return

    success, result = enter_vehicle(plate)

    if not success:
        messagebox.showwarning("提醒", result)
        return

    gate_label.config(text="柵欄門：開啟")

    messagebox.showinfo(
        "進場成功",
        f"車牌：{plate}\n"
        f"進場時間：{result.strftime('%Y-%m-%d %H:%M:%S')}"
    )

    gate_label.config(text="柵欄門：關閉")

    # 進場後立即更新紀錄
    update_table()


# 車輛出場
def car_exit():

    plate = plate_entry.get().strip().upper()

    if not plate:
        messagebox.showwarning("提醒", "請輸入車牌！")
        return

    if not is_valid_plate(plate):
        messagebox.showwarning(
            "格式錯誤",
            "請輸入正確車牌格式，例如 ABC-1234"
        )
        return

    result = exit_vehicle(plate)

    if result is None:
        messagebox.showwarning(
            "提醒",
            "查無此車輛的進場紀錄！"
        )
        return

    gate_label.config(text="柵欄門：開啟")

    messagebox.showinfo(
        "出場成功",
        f"車牌：{plate}\n"
        f"進場時間：{result['entry_time']}\n"
        f"出場時間：{result['exit_time']}\n"
        f"停車時間：{result['minutes']} 分鐘\n"
        f"停車費用：{result['fee']} 元"
    )

    gate_label.config(text="柵欄門：關閉")

    # 出場後立即更新紀錄
    update_table()


# 車牌查詢
# 車牌查詢
def search_vehicle():

    plate = plate_entry.get().strip().upper()

    if not plate:
        messagebox.showwarning(
            "提醒",
            "請輸入車牌號碼！"
        )
        return

    result = find_vehicle(plate)

    if result == "格式錯誤":
        messagebox.showwarning(
            "格式錯誤",
            "請輸入正確車牌格式，例如 ABC-1234"
        )
        return

    if result is None:
        messagebox.showinfo(
            "查詢結果",
            f"車牌：{plate}\n"
            f"目前不在停車場內。"
        )
        return

    # 計算停車時間與目前預估費用
    duration = calculate_duration(result)
    fee = calculate_current_fee(result)

    messagebox.showinfo(
        "查詢結果",
        f"車牌：{plate}\n"
        f"目前狀態：停車場內\n"
        f"進場時間：{result.strftime('%Y-%m-%d %H:%M:%S')}\n"
        f"已停車時間：{duration}\n"
        f"目前預估停車費：${fee} 元"
    )


# 每 10 秒自動更新停車時間
def refresh_table():

    update_table()
    window.after(10000, refresh_table)


# 標題
title = tk.Label(
    window,
    text="智慧停車場管理系統",
    font=("Arial", 22, "bold")
)
title.pack(pady=20)


# 今日日期與收費類型
day_type = get_day_type()

day_type_label = tk.Label(
    window,
    text=f"今日收費類型：{day_type}",
    font=("Arial", 16, "bold"),
    fg="blue"
)
day_type_label.pack(pady=5)


# 顯示收費標準
if day_type == "平日":
    rate_text = "每小時 $30｜當日上限 $120"
else:
    rate_text = "每小時 $40｜當日上限 $400"

rate_label = tk.Label(
    window,
    text=rate_text,
    font=("Arial", 12)
)
rate_label.pack(pady=5)


# 顯示剩餘車位
parking_label = tk.Label(
    window,
    text="剩餘車位：15",
    font=("Arial", 14, "bold"),
    fg="green"
)
parking_label.pack(pady=10)


# 車牌輸入區
plate_label = tk.Label(
    window,
    text="車牌號碼：",
    font=("Arial", 12)
)
plate_label.pack()

plate_entry = tk.Entry(
    window,
    font=("Arial", 16),
    justify="center"
)
plate_entry.pack(pady=10)


# 隨機車牌按鈕
random_button = tk.Button(
    window,
    text="隨機產生車牌",
    command=random_plate
)
random_button.pack(pady=5)


# 進出場與查詢按鈕
button_frame = tk.Frame(window)
button_frame.pack(pady=15)

enter_button = tk.Button(
    button_frame,
    text="車輛進場",
    command=car_enter,
    width=15,
    bg="lightblue"
)
enter_button.pack(side=tk.LEFT, padx=5)

exit_button = tk.Button(
    button_frame,
    text="車輛出場",
    command=car_exit,
    width=15,
    bg="lightgreen"
)
exit_button.pack(side=tk.LEFT, padx=5)

search_button = tk.Button(
    button_frame,
    text="車牌查詢",
    command=search_vehicle,
    width=15,
    bg="lightyellow"
)
search_button.pack(side=tk.LEFT, padx=5)


# 柵欄門狀態
gate_label = tk.Label(
    window,
    text="柵欄門：關閉",
    font=("Arial", 12)
)
gate_label.pack(pady=10)


# 停車紀錄標題
record_label = tk.Label(
    window,
    text="目前停車紀錄",
    font=("Arial", 15, "bold")
)
record_label.pack(pady=10)


# 停車紀錄表格
table = ttk.Treeview(
    window,
    columns=("plate", "time", "duration"),
    show="headings"
)

table.heading("plate", text="車牌號碼")
table.heading("time", text="進場時間")
table.heading("duration", text="已停車時間")

table.column("plate", width=120, anchor="center")
table.column("time", width=200, anchor="center")
table.column("duration", width=150, anchor="center")

table.pack(fill=tk.BOTH, expand=True, padx=20)


# 啟動介面
update_table()
window.after(10000, refresh_table)

window.mainloop()
