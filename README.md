# Aura Villa 訂房練習

依北科大 Web App Design 5 的 [Flask 範例](https://github.com/mfshiu/myflaskapp) 與 auravilla.sql 的 BookOrder 欄位設計。這是公開課堂示範，請使用虛構暱稱和測試電話。首頁顯示最新 50 筆紀錄，不顯示電話。

## Render 部署

1. 在 Render 建立免費 PostgreSQL 資料庫，選 Singapore。Web Service 也選同區域、Free、Python 3，連接本專案 main 分支。
2. 在 Environment 設定 DATABASE_URL（資料庫內部連線網址）及 SECRET_KEY（隨機產生）。請勿提交 .env 或將實際值加入 README。
3. Build Command 使用 `pip install -r requirements.txt`。
4. Start Command 使用 `flask --app app init-db && gunicorn app:app`。初始化會建立缺少的 BookOrder 表，只在空表加入三筆虛構資料。已有訂單會保留。
5. 等待 Live 後開啟服務網址，新增一筆測試訂單。開啟自動部署後，修改 templates/index.html 的標題並推送到 main，確認新版本上線。

## pgAdmin 與資料載入

在 Register Server 的 Connection 分頁使用 Render 外部連線資訊，填入完整主機名稱、連接埠、資料庫、使用者和密碼，SSL 模式選 Require。可用 Query Tool 執行 schema.sql 手動初始化，或讓啟動指令自動載入。公開示範不匯入原始個資。

```sql
SELECT book_id, check_in_date, check_out_date, booker_name, booked_rooms
FROM "BookOrder" ORDER BY book_id DESC LIMIT 10;
```

## 本機執行

使用 Python 3.13 與獨立的 PostgreSQL 練習資料庫。複製 .env.example 為 .env，填入本機連線資訊和隨機金鑰。

```sh
python -m pip install -r requirements.txt
python -m flask --app app init-db
python -m flask --app app run
```

開啟 http://127.0.0.1:5000/ 。同房日期重疊會拒絕，前一筆退房當日可再次入住。
