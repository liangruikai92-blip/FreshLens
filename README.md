# FreshLens 鮮視界（Streamlit 版）

AI 影像辨識冰箱食材管理的產品介紹網站，含介紹影片與可操作的產品體驗示範。

## 本機執行

```bash
pip install -r requirements.txt
streamlit run app.py
```

瀏覽器會自動開啟 http://localhost:8501

## 部署到 Streamlit Community Cloud（免費，取得公開網址）

1. 把整個資料夾上傳到 GitHub（新 repo，公開或私人皆可）。
2. 到 https://share.streamlit.io 用 GitHub 登入 → New app。
3. 選擇該 repo，Main file path 填 `app.py`，按 Deploy。
4. 完成後會得到 `https://xxx.streamlit.app` 的網址，可直接分享。

## 檔案結構

```
app.py              主程式
requirements.txt    套件需求
.streamlit/config.toml  配色與靜態檔案設定（影片需要 enableStaticServing）
assets/             LOGO、主視覺
static/             介紹影片 FreshLens.mp4 與影片封面
```

## 注意

- 「產品體驗」是前端模擬示範，辨識結果為預設資料，並非真正的 AI 辨識。
- 資料只存在每位訪客自己的連線中，重新整理頁面後會回到初始狀態。
- 聯絡資訊的 Email 為示意用的 `contact@freshlens.example`，請改成實際信箱（在 `app.py` 搜尋 `freshlens.example`）。
- 聯絡表單不會真的寄出訊息。
