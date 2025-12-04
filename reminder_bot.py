import sqlite3
import time
import requests
import datetime

DB_NAME = 'finance_v4.db'

def send_line_msg(token, msg):
    """發送 LINE 訊息"""
    url = "https://notify-api.line.me/api/notify"
    headers = {"Authorization": "Bearer " + token}
    data = {"message": msg}
    try:
        requests.post(url, headers=headers, data=data)
    except Exception as e:
        print(f"發送錯誤: {e}")

def check_reminders():
    print("🤖 記帳提醒機器人已啟動... (按 Ctrl+C 結束)")
    while True:
        # 1. 取得現在時間 (例如 "20:00")
        now_time = datetime.datetime.now().strftime("%H:%M")
        
        # 2. 連接資料庫
        try:
            conn = sqlite3.connect(DB_NAME)
            c = conn.cursor()
            
            # 3. 找出所有「設定了 LINE Token」且「時間是現在」的使用者
            c.execute("SELECT username, line_token FROM users WHERE notify_time = ? AND line_token != ''", (now_time,))
            users_to_notify = c.fetchall()
            conn.close()
            
            # 4. 逐一發送通知
            for user, token in users_to_notify:
                print(f"⏰ 時間到！正在發送通知給 {user}...")
                msg = f"\n【記帳提醒】\n嗨 {user}，現在是 {now_time} 了！\n今天有花錢嗎？別忘了記上一筆喔！💰"
                send_line_msg(token, msg)
                
            # 5. 如果有發送，為了避免同一分鐘重複發送，休息 60 秒
            if users_to_notify:
                time.sleep(60)
            else:
                # 沒事做就休息 30 秒再檢查
                time.sleep(30)
                
        except Exception as e:
            print(f"發生錯誤: {e}")
            time.sleep(30)

if __name__ == "__main__":
    check_reminders()