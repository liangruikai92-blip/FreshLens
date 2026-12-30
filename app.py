import time
from collections import Counter
from pathlib import Path

import streamlit as st

ASSETS = Path(__file__).parent / "assets"

st.set_page_config(
    page_title="FreshLens 鮮視界｜一拍掌握新鮮，智慧管理每一天",
    page_icon=str(ASSETS / "logo.png"),
    layout="wide",
)

DEFAULT_CATS = ["蔬菜", "水果", "蛋奶", "肉類", "飲料", "其他"]

DEFAULT_FOODS = {
    "tomato":   {"name": "番茄",   "emoji": "🍅", "unit": "顆", "days": 5,  "cat": "蔬菜"},
    "egg":      {"name": "雞蛋",   "emoji": "🥚", "unit": "顆", "days": 14, "cat": "蛋奶"},
    "broccoli": {"name": "花椰菜", "emoji": "🥦", "unit": "朵", "days": 4,  "cat": "蔬菜"},
    "milk":     {"name": "牛奶",   "emoji": "🥛", "unit": "瓶", "days": 3,  "cat": "蛋奶"},
    "pepper":   {"name": "甜椒",   "emoji": "🫑", "unit": "顆", "days": 7,  "cat": "蔬菜"},
    "onion":    {"name": "洋蔥",   "emoji": "🧅", "unit": "顆", "days": 20, "cat": "蔬菜"},
    "yogurt":   {"name": "優格",   "emoji": "🥣", "unit": "杯", "days": 6,  "cat": "蛋奶"},
    "juice":    {"name": "果汁",   "emoji": "🧃", "unit": "瓶", "days": 10, "cat": "飲料"},
}

FRIDGE_ITEMS = [("tomato", 3), ("egg", 6), ("milk", 1), ("broccoli", 1), ("pepper", 2), ("yogurt", 2)]

RECIPES = [
    ("番茄炒蛋", ["番茄", "雞蛋"]),
    ("花椰菜炒蛋", ["花椰菜", "雞蛋"]),
    ("蔬菜蛋捲", ["雞蛋", "甜椒", "洋蔥"]),
    ("番茄洋蔥濃湯", ["番茄", "洋蔥"]),
    ("奶香花椰菜濃湯", ["花椰菜", "牛奶", "洋蔥"]),
    ("彩椒番茄沙拉", ["甜椒", "番茄"]),
]

PLANS = [
    {"name": "月方案", "price": 60, "period": "月", "per": "NT$60 / 月", "note": "彈性體驗，隨時可停"},
    {"name": "半年方案", "price": 320, "period": "半年", "per": "約 NT$53 / 月", "note": "比月繳省 NT$40"},
    {"name": "年方案", "price": 620, "period": "一年", "per": "約 NT$52 / 月", "note": "比月繳省 NT$100", "best": True},
]
PLAN_NAMES = [p["name"] for p in PLANS]

TEAM = "陳學綸（首頁）・梁芮愷（品牌介紹）・陳欣葦（產品介紹）・賴竺妍（核心功能）・鄭童瑜（影片展示）・郭孟杰（產品體驗）・鄭兆均（聯絡我們）"

st.markdown(
    """
<style>
.block-container { padding-top: 2rem; max-width: 1180px; }
.fl-nav { display: flex; flex-wrap: wrap; gap: .4rem 1.4rem; padding: .6rem 0 1rem; border-bottom: 1px solid rgba(38,63,80,.12); margin-bottom: 1rem; }
.fl-nav a { color: #263F50 !important; text-decoration: none !important; font-weight: 600; }
.fl-nav a:hover { color: #39866A !important; }
.fl-eyebrow { color: #39866A; font-weight: 700; letter-spacing: .08em; margin: 3rem 0 -.6rem; }
.fl-chip { display: inline-block; background: #fff; padding: .25rem .8rem; border-radius: 999px; margin: 0 .4rem .4rem 0; box-shadow: 0 4px 14px rgba(38,63,80,.1); font-size: .92rem; }
.fl-swatch { border-radius: 16px; padding: .8rem; background: #fff; box-shadow: 0 6px 18px rgba(38,63,80,.1); }
.fl-swatch div { height: 64px; border-radius: 12px; border: 1px solid rgba(0,0,0,.1); margin-bottom: .4rem; }
.fl-scan { height: 180px; border-radius: 20px; background: linear-gradient(160deg,#dfe9e4,#f3f6f4); display: grid; place-items: center; font-size: 4.5rem; border: 3px dashed #39866A55; }
.fl-big { font-size: 1.8rem; line-height: 1.6; }
</style>
""",
    unsafe_allow_html=True,
)


def init_state():
    ss = st.session_state
    if "init" in ss:
        return
    ss.init = True
    ss.foods = {k: dict(v) for k, v in DEFAULT_FOODS.items()}
    ss.cats = list(DEFAULT_CATS)
    ss.stock = [
        {"key": k, "qty": q, "days": DEFAULT_FOODS[k]["days"], "cat": DEFAULT_FOODS[k]["cat"]}
        for k, q in [("broccoli", 1), ("tomato", 4), ("egg", 6), ("milk", 1)]
    ]
    ss.recognized = None
    ss.custom_n = 0
    ss.scene = "fridge"
    ss.filter_cat = "全部"
    ss.pre_plan = "年方案"


init_state()
ss = st.session_state


def eyebrow(text):
    st.markdown(f'<div class="fl-eyebrow">{text}</div>', unsafe_allow_html=True)


def scene_label(k):
    if k == "fridge":
        return "🧊 整個冰箱"
    f = ss.foods[k]
    return f"{f['emoji']} {f['name']}"


def reset_recognized():
    ss.recognized = None


def add_category():
    name = ss.get("new_cat", "").strip()
    if not name:
        ss.cat_msg = ("error", "請輸入分類名稱")
    elif name in ss.cats:
        ss.cat_msg = ("error", f"「{name}」已經存在")
    else:
        ss.cats.append(name)
        ss.new_cat = ""
        ss.cat_msg = ("success", f"已新增分類「{name}」，現在可以在下拉選單中選用")


def add_item():
    name = ss.get("ci_name", "").strip()
    emoji = ss.get("ci_emoji", "").strip() or "📦"
    unit = ss.get("ci_unit", "").strip() or "個"
    days = int(ss.get("ci_days", 7))
    if not name:
        ss.item_msg = ("error", "請輸入品項名稱")
    elif any(f["name"] == name for f in ss.foods.values()):
        ss.item_msg = ("error", f"「{name}」已經存在")
    else:
        ss.custom_n += 1
        key = f"custom{ss.custom_n}"
        ss.foods[key] = {"name": name, "emoji": emoji, "unit": unit, "days": days, "cat": ss.ci_cat}
        ss.scene = key
        ss.recognized = None
        ss.ci_name = ""
        ss.ci_emoji = ""
        ss.ci_unit = ""
        ss.item_msg = ("success", f"已新增品項「{name}」，可以直接按「拍照辨識」")


def add_to_stock():
    for it in ss.recognized:
        k = it["key"]
        cat = it["cat"]
        row = next((s for s in ss.stock if s["key"] == k), None)
        if row:
            row["qty"] += it["qty"]
            row["days"] = ss.foods[k]["days"]
            row["cat"] = cat
        else:
            ss.stock.append({"key": k, "qty": it["qty"], "days": ss.foods[k]["days"], "cat": cat})
    n = len(ss.recognized)
    ss.recognized = None
    st.toast(f"已將 {n} 種品項依分類加入庫存，可到「庫存查詢」查看", icon="🎉")


def set_stock_cat(key, wkey):
    row = next((s for s in ss.stock if s["key"] == key), None)
    if row:
        row["cat"] = ss[wkey]


def set_rec_cat(i, wkey):
    ss.recognized[i]["cat"] = ss[wkey]


def delete_item(key):
    ss.stock = [s for s in ss.stock if s["key"] != key]


def pick_plan(name):
    ss.pre_plan = name


def show_msg(name):
    msg = ss.pop(name, None)
    if msg:
        (st.error if msg[0] == "error" else st.success)(msg[1])


def expiry_badge(days):
    if days <= 2:
        return f":red-badge[{days} 天後到期]"
    if days <= 5:
        return f":orange-badge[{days} 天後到期]"
    return f":green-badge[還有 {days} 天]"


# ───────────────────────── 01 首頁 ─────────────────────────
st.markdown(
    """
<div class="fl-nav">
<a href="#brand" target="_self">品牌介紹</a>
<a href="#product" target="_self">產品介紹</a>
<a href="#features" target="_self">核心功能</a>
<a href="#video" target="_self">影片展示</a>
<a href="#demo" target="_self">產品體驗</a>
<a href="#pricing" target="_self">價格方案</a>
<a href="#ai" target="_self">AI 協作說明</a>
<a href="#contact" target="_self">聯絡我們</a>
</div>
""",
    unsafe_allow_html=True,
)

left, right = st.columns([1.1, 1.3], vertical_alignment="center", gap="large")
with left:
    st.image(str(ASSETS / "logo.png"), width=90)
    st.caption("AI 影像辨識 · 冰箱食材管理")
    st.markdown("<h1 style='white-space:nowrap;font-size:clamp(2rem,3.6vw,3rem)'>FreshLens <span style='color:#39866A'>鮮視界</span></h1>", unsafe_allow_html=True)
    st.markdown("<h3 style='line-height:1.5;font-weight:500'>一拍掌握新鮮，<br>智慧管理每一天。</h3>", unsafe_allow_html=True)
    st.markdown(
        '<span class="fl-chip">📷 AI 食材辨識</span><span class="fl-chip">📋 庫存管理</span>'
        '<span class="fl-chip">🔔 效期提醒</span>',
        unsafe_allow_html=True,
    )
    st.markdown("[▶ 觀看介紹影片](#video) 　｜　 [立即體驗](#demo) 　｜　 [立即預購](#pricing)")
with right:
    st.image(str(ASSETS / "hero.jpg"), width="stretch")

# ───────────────────────── 02 品牌介紹 ─────────────────────────
eyebrow("01 · 品牌介紹")
st.header("讓每一份食材，都被好好用完", anchor="brand")
c1, c2 = st.columns(2)
with c1.container(border=True, height=270):
    st.subheader("品牌理念")
    st.write(
        "FreshLens 的名字來自「Fresh（新鮮）」與「Lens（鏡頭）」。我們相信只要「看得清楚」，就能「用得完整」："
        "用鏡頭看見冰箱裡有什麼，用 AI 幫你記住、提醒並規劃。"
    )
    st.write("LOGO 以冰箱、相機光圈與綠葉組成，象徵科技、食材與環保三者合一。")
with c2.container(border=True, height=270):
    st.subheader("開發動機")
    st.write(
        "冰箱塞得越滿，越容易忘記裡面有什麼。食材放到過期、重複購買、不知道今天要煮什麼，"
        "都是家庭與租屋族常見的困擾，最後只能把食物丟掉。"
    )
    st.write("我們希望用一支手機，不必購買智慧冰箱，就能減少食物浪費。")

st.subheader("品牌識別")
s1, s2, s3 = st.columns(3)
for col, (color, name) in zip([s1, s2, s3], [("#39866A", "新鮮綠"), ("#F6F2E8", "奶油白"), ("#263F50", "科技深藍")]):
    col.markdown(
        f'<div class="fl-swatch"><div style="background:{color}"></div><b>{name}</b><br><code>{color}</code></div>',
        unsafe_allow_html=True,
    )
st.caption("視覺風格：簡約、清新、現代科技感，以圓角圖形與簡潔線條呈現，讓使用者感受到方便、可靠與環保的品牌形象。")

# ───────────────────────── 03 產品介紹 ─────────────────────────
eyebrow("02 · 產品介紹")
st.header("只需要一支手機", anchor="product")
p1, p2, p3 = st.columns(3)
with p1.container(border=True, height=350):
    st.markdown("### 🎯 產品定位")
    st.write(
        "以 AI 影像辨識為核心的冰箱管理系統。拍下冰箱內部，就能自動辨識裡面有哪些食品或商品，"
        "並進一步做到食材管理、庫存管理與保存期限提醒。"
    )
with p2.container(border=True, height=350):
    st.markdown("### 👥 目標客群")
    st.markdown(
        "**主要客群**：有開伙習慣的 2–4 人家庭，尤其是生活忙碌、沒時間經常整理冰箱的雙薪家庭\n\n"
        "**次要客群**：偶爾下廚、採買與料理時間不固定的使用者\n\n"
        "**常見使用者**：20–30 歲學生與上班族、30–50 歲外食或自煮族、50–80 歲想避免重複購買的長輩"
    )
with p3.container(border=True, height=350):
    st.markdown("### ✨ 產品優勢")
    st.markdown(
        "- **零硬體門檻**：不必購買智慧冰箱或額外設備\n"
        "- **操作簡單**：拍一張冰箱照片，就能自動建立庫存\n"
        "- **辨識可靠**：將 AI 辨識準確度列為重要品質管理項目\n"
        "- **集中提醒**：快到期的食材一次通知，不被頻繁推播打擾\n"
        "- **採買好幫手**：買菜時用手機查看冰箱現有食材，避免重複購買"
    )

# ───────────────────────── 04 核心功能 ─────────────────────────
eyebrow("03 · 核心功能")
st.header("四個功能，管好整個冰箱", anchor="features")
FEATURES = [
    ("📷", "AI 食材辨識", "拍下冰箱內部，AI 影像辨識自動認出裡面有哪些食品或商品，以及各自的數量。"),
    ("📋", "庫存管理", "辨識結果自動整理成庫存清單，隨時查詢冰箱裡有什麼、剩多少，採買前不再重複購買。"),
    ("🔔", "期限提醒", "記錄每樣食品的保存期限，快到期的優先通知，讓你及時吃完而不是丟掉。"),
    ("🍳", "食譜推薦", "依照現有食材推薦料理，例如番茄加雞蛋就是番茄炒蛋。"),
]
for col, (icon, title, text) in zip(st.columns(4), FEATURES):
    with col.container(border=True, height=250):
        st.markdown(f'<div class="fl-big">{icon}</div>', unsafe_allow_html=True)
        st.markdown(f"**{title}**")
        st.write(text)

# ───────────────────────── 05 影片展示 ─────────────────────────
eyebrow("04 · 影片展示")
st.header("一支影片看懂 FreshLens", anchor="video")
st.caption("宣傳影片、操作示範與使用情境。")
_, vcol, _ = st.columns([0.05, 1, 0.05])
with vcol:
    st.markdown(
        '<video controls preload="metadata" playsinline poster="app/static/poster.jpg" '
        'style="width:100%;border-radius:20px;background:#000;box-shadow:0 16px 40px rgba(38,63,80,.25)">'
        '<source src="app/static/FreshLens.mp4" type="video/mp4"></video>',
        unsafe_allow_html=True,
    )

# ───────────────────────── 06 產品體驗 ─────────────────────────
eyebrow("05 · 產品體驗")
st.header("親手試試看", anchor="demo")
st.caption("以下為互動示範：影像辨識 → 建立庫存與保存期限 → 取得食譜推薦。（模擬資料，並非真正的 AI 辨識）")

tab_scan, tab_stock, tab_recipe = st.tabs(["📷 影像辨識", "📋 庫存查詢", "🍳 食譜推薦"])

with tab_scan:
    st.write("選一樣放進冰箱的食品或商品，模擬用手機拍攝冰箱內部：")
    scene = st.pills(
        "拍攝內容",
        ["fridge"] + list(ss.foods),
        format_func=scene_label,
        selection_mode="single",
        key="scene",
        on_change=reset_recognized,
        label_visibility="collapsed",
    )

    with st.expander("＋ 自訂品項"):
        with st.form("item_form", border=False):
            a, b, c, d, e = st.columns([2, 1, 1, 1.3, 1.5])
            a.text_input("名稱", key="ci_name", max_chars=10, placeholder="例如：豆腐")
            b.text_input("圖示", key="ci_emoji", max_chars=4, placeholder="例如 🍱")
            c.text_input("單位", key="ci_unit", max_chars=3, placeholder="盒")
            d.number_input("保存天數", key="ci_days", min_value=1, max_value=365, value=7, step=1)
            e.selectbox("分類", ss.cats, key="ci_cat")
            st.form_submit_button("新增品項", on_click=add_item)
        show_msg("item_msg")

    with st.form("cat_form", border=False):
        a, b = st.columns([3, 1], vertical_alignment="bottom")
        a.text_input("自訂分類", key="new_cat", max_chars=8, placeholder="例如：早餐、備料")
        b.form_submit_button("＋ 新增分類", on_click=add_category)
    show_msg("cat_msg")

    preview, result = st.columns([1, 2.4], vertical_alignment="center", gap="large")
    with preview:
        emoji = "📷" if scene is None else ("🧊" if scene == "fridge" else ss.foods[scene]["emoji"])
        st.markdown(f'<div class="fl-scan">{emoji}</div>', unsafe_allow_html=True)

    with result:
        if st.button("📷 拍照辨識", type="primary", disabled=scene is None):
            with st.spinner("AI 辨識中…"):
                time.sleep(1.2)
            items = FRIDGE_ITEMS if scene == "fridge" else [(scene, 1)]
            ss.recognized = [{"key": k, "qty": q, "cat": ss.foods[k]["cat"]} for k, q in items]

        if scene is None:
            st.info("請先選擇要拍攝的內容")
        elif not ss.recognized:
            st.info("按下「拍照辨識」開始")
        else:
            st.success(f"辨識到 {len(ss.recognized)} 種品項，AI 已建議分類，你可以自行修改：")
            for i, it in enumerate(ss.recognized):
                f = ss.foods[it["key"]]
                a, b = st.columns([3, 1.4], vertical_alignment="center")
                a.markdown(f"{f['emoji']} **{f['name']}** × {it['qty']} {f['unit']}　:gray[保存約 {f['days']} 天]")
                wkey = f"rc_{it['key']}_{len(ss.cats)}"
                b.selectbox(
                    "分類",
                    ss.cats,
                    index=ss.cats.index(it["cat"]),
                    key=wkey,
                    on_change=set_rec_cat,
                    args=(i, wkey),
                    label_visibility="collapsed",
                )
            st.button("加入庫存", on_click=add_to_stock)

with tab_stock:
    q = st.text_input("搜尋", placeholder="搜尋食材，例如：番茄", label_visibility="collapsed")
    counts = Counter(s["cat"] for s in ss.stock)
    st.pills(
        "分類篩選",
        ["全部"] + ss.cats,
        format_func=lambda c: f"{c} {len(ss.stock) if c == '全部' else counts.get(c, 0)}",
        selection_mode="single",
        key="filter_cat",
        label_visibility="collapsed",
    )
    cat_filter = ss.filter_cat or "全部"
    rows = sorted(
        (
            s for s in ss.stock
            if q.strip() in ss.foods[s["key"]]["name"] and (cat_filter == "全部" or s["cat"] == cat_filter)
        ),
        key=lambda s: s["days"],
    )
    if not rows:
        st.info("找不到符合的食材")
    for s in rows:
        f = ss.foods[s["key"]]
        with st.container(border=True):
            c = st.columns([0.5, 1.8, 1.2, 1.7, 1.8, 0.6], vertical_alignment="center")
            c[0].markdown(f'<span class="fl-big">{f["emoji"]}</span>', unsafe_allow_html=True)
            c[1].markdown(f"**{f['name']}**")
            c[2].markdown(f":gray[× {s['qty']} {f['unit']}]")
            wkey = f"sc_{s['key']}_{len(ss.cats)}"
            c[3].selectbox(
                f"{f['name']}的分類",
                ss.cats,
                index=ss.cats.index(s["cat"]),
                key=wkey,
                on_change=set_stock_cat,
                args=(s["key"], wkey),
                label_visibility="collapsed",
            )
            c[4].markdown(expiry_badge(s["days"]))
            c[5].button("✕", key=f"del_{s['key']}", on_click=delete_item, args=(s["key"],), help="移除")

with tab_recipe:
    have = {ss.foods[s["key"]]["name"] for s in ss.stock}
    soon = [ss.foods[s["key"]]["name"] for s in ss.stock if s["days"] <= 3]
    st.write(f"⏰ {'、'.join(soon)} 快到期了，優先推薦用得到的料理。" if soon else "依照目前庫存為你推薦：")
    scored = []
    for name, need in RECIPES:
        missing = [n for n in need if n not in have]
        if len(missing) < len(need):
            scored.append((name, need, missing, sum(n in soon for n in need)))
    scored.sort(key=lambda r: (len(r[2]), -r[3]))
    if not scored:
        st.info("庫存是空的，先去「影像辨識」加入一些食材吧！")
    for i in range(0, len(scored), 3):
        for col, (name, need, missing, _) in zip(st.columns(3), scored[i:i + 3]):
            with col.container(border=True):
                st.markdown(f"**{name}**")
                st.caption(f"食材：{'、'.join(need)}")
                if missing:
                    st.markdown(f":orange[還缺：{'、'.join(missing)}]")
                else:
                    st.markdown(":green[✔ 食材齊全，現在就能做]")

# ───────────────────────── 07 價格方案 ─────────────────────────
eyebrow("06 · 價格方案")
st.header("選一個適合你的方案", anchor="pricing")
st.caption("所有方案都包含完整功能：AI 食材辨識、庫存管理、期限提醒、食譜推薦。時間越長越划算。")
for col, plan in zip(st.columns(3), PLANS):
    with col.container(border=True, height=330):
        if plan.get("best"):
            st.markdown(":green-badge[最划算]")
        else:
            st.markdown("&nbsp;", unsafe_allow_html=True)
        st.markdown(f"### {plan['name']}")
        st.markdown(
            f"<div style='font-size:2.4rem;font-weight:800;color:#39866A;line-height:1.1'>NT${plan['price']}"
            f"<span style='font-size:1rem;color:#263F50;font-weight:500'> / {plan['period']}</span></div>",
            unsafe_allow_html=True,
        )
        st.write(plan["per"])
        st.caption(plan["note"])
        st.button(
            "預購",
            key=f"pick_{plan['name']}",
            type="primary" if plan.get("best") else "secondary",
            on_click=pick_plan,
            args=(plan["name"],),
            width="stretch",
        )

st.subheader("預購登記")
with st.container(border=True):
    with st.form("preorder_form", border=False):
        pa, pb, pc = st.columns(3)
        pre_plan = pa.selectbox("預購方案", PLAN_NAMES, key="pre_plan")
        pre_name = pb.text_input("姓名", key="pre_name")
        pre_email = pc.text_input("Email", key="pre_email")
        pre_sent = st.form_submit_button("送出預購", type="primary")
    if pre_sent:
        if not pre_name.strip() or "@" not in pre_email or "." not in pre_email.split("@")[-1]:
            st.error("請填寫姓名與正確的 Email。")
        else:
            st.success(f"謝謝 {pre_name.strip()}，已收到你的「{pre_plan}」預購登記！")
    st.caption("還有疑問嗎？歡迎到[聯絡我們](#contact)洽詢。")

# ───────────────────────── 08 AI 協作說明 ─────────────────────────
eyebrow("07 · AI 協作說明")
st.header("我們如何與 AI 一起完成這個專案", anchor="ai")
AI_NOTES = [
    ("🤝 AI 協助的部分", "提供品牌命名與配色建議、產生主視覺概念，以及整理供應鏈流程與可能的風險。"),
    ("✅ 採用的建議", "採用簡約、清新的科技風格，並將 AI 辨識準確度列為重要的品質管理項目。"),
    ("✏️ 修改的部分", "AI 生成的供應鏈示意圖偏向實體智慧冰箱的製造與配送，但我們的產品是軟體系統，因此改成以資料取得、系統開發、測試及網站部署為主的流程。"),
    ("🚫 否決的建議", "不採用必須購買專用智慧冰箱或額外硬體才能使用的產品方向，因為這不符合我們降低設備門檻的核心價值。"),
]
for row in (AI_NOTES[:2], AI_NOTES[2:]):
    for col, (title, text) in zip(st.columns(2), row):
        with col.container(border=True, height=190):
            st.markdown(f"**{title}**")
            st.write(text)

st.subheader("產品中的 AI")
st.write(
    "本產品以 AI 影像辨識為核心，自動辨識並記錄冰箱內的食材，降低人工管理的負擔；"
    "再結合食材保存資訊與 AI 食譜推薦，提供期限提醒與料理建議。"
    "我們也會評估辨識準確度、食譜推薦的實用性與開發成本，依實際使用需求調整功能，避免過度複雜化。"
)
st.markdown("**我們的流程**")
f1, f2, f3, f4 = st.columns(4)
for col, (t, d) in zip([f1, f2, f3, f4], [
    ("1 資料取得", "蒐集食材影像與保存資訊"),
    ("2 系統開發", "AI 辨識、庫存、提醒與食譜"),
    ("3 測試", "驗證辨識準確度與使用體驗"),
    ("4 網站部署", "上線並持續依回饋調整"),
]):
    col.markdown(f'<div class="fl-swatch"><b>{t}</b><br><small>{d}</small></div>', unsafe_allow_html=True)

# ───────────────────────── 09 聯絡我們 ─────────────────────────
eyebrow("08 · 聯絡我們")
st.header("洽詢與回饋", anchor="contact")
c1, c2 = st.columns(2)
with c1.container(border=True):
    st.subheader("聯絡資訊")
    st.markdown("📧 Email：contact@freshlens.example  \n🏫 專案團隊：FreshLens 鮮視界")
    st.caption("你的意見會幫助我們讓辨識更準確、功能更貼近生活。")
with c2.container(border=True):
    with st.form("contact_form", clear_on_submit=False, border=False):
        name = st.text_input("姓名")
        email = st.text_input("Email")
        kind = st.selectbox("類型", ["預購洽詢", "使用意見", "功能建議", "合作洽談", "其他"])
        message = st.text_area("訊息", height=110)
        sent = st.form_submit_button("送出", type="primary")
    if sent:
        if not name.strip() or not message.strip() or "@" not in email or "." not in email.split("@")[-1]:
            st.error("請完整填寫姓名、正確的 Email 與訊息。")
        else:
            st.success(f"謝謝 {name.strip()}，我們已收到你的回饋！")

st.divider()
st.markdown(
    f"<div style='text-align:center'><b>FreshLens 鮮視界</b>　一拍掌握新鮮，智慧管理每一天。<br>"
    f"<small>網頁製作團隊：{TEAM}</small><br><small>© 2026 FreshLens. 課程專案作品。</small></div>",
    unsafe_allow_html=True,
)
