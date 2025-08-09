import streamlit as st
from supabase import create_client
from datetime import datetime, timezone, timedelta

# タイムゾーン（日本時間）
JST = timezone(timedelta(hours=9))

# --- Streamlit Secrets から取得 ---
url = st.secrets["https://vailqrxbktsywqrvnrlo.supabase.co"]
key = st.secrets["eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InZhaWxxcnhia3RzeXdxcnZucmxvIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTQ3NDIyMTEsImV4cCI6MjA3MDMxODIxMX0.BNJ6HpuUTQxdZCK6XBGTTJL1eOtWkL0WrTIcLg--9L8"]
supabase = create_client(url, key)

st.title("受付フォーム")

# ページ読み込み時刻を記録
if "start_time" not in st.session_state:
    st.session_state.start_time = datetime.now(JST)

with st.form("form"):
    name = st.text_input("お名前")
    
    # --- 相談者区分 ---
    category_person = st.selectbox(
        "相談者区分",
        ["学部学生", "大学院生", "科目等履修生", "その他"]
    )
    if category_person == "その他":
        category_person_other = st.text_input("その他の相談者区分を入力")
        if category_person_other:
            category_person += f"（{category_person_other}）"
    
    # --- 対応内容種別 ---
    category_content = st.selectbox(
        "対応内容種別",
        ["大判プリンター", "Wifi接続", "特定の授業に関する質問", "履修相談", "その他"]
    )
    if category_content == "その他":
        category_content_other = st.text_input("その他の対応内容を入力")
        if category_content_other:
            category_content += f"（{category_content_other}）"
    
    # --- 解決状況 ---
    category_status = st.selectbox(
        "解決状況",
        ["解決", "解決（計算機センター教職員へ対応依頼）","部分解決", "未解決（継続対応）", "未解決（計算機センター教職員へ対応依頼）", "その他"]
    )
    if category_status == "その他":
        category_status_other = st.text_input("その他の解決状況を入力")
        if category_status_other:
            category_status += f"（{category_status_other}）"

    question = st.text_area("質問内容")
    answer = st.text_area("回答（任意）")
    submitted = st.form_submit_button("送信")

if submitted:
    end_time = datetime.now(JST)
    data = {
        "name": name,
        "person_category": category_person,
        "content_category": category_content,
        "status_category": category_status,
        "question": question,
        "answer": answer,
        "start_time": st.session_state.start_time.isoformat(),
        "end_time": end_time.isoformat()
    }
    supabase.table("qa").insert(data).execute()
    st.success("保存しました！")

# データ表示
st.subheader("質問・回答一覧")
records = supabase.table("qa").select("*").order("start_time", desc=True).execute()
st.dataframe(records.data)
