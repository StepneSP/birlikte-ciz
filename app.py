import os, re, base64
from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components
from dotenv import load_dotenv

ROOT = Path(__file__).parent
load_dotenv(ROOT / ".env")
st.set_page_config(page_title="Birlikte Çiz", page_icon="🖊️", layout="wide")
draw_canvas = components.declare_component("shared_canvas", path=str(ROOT / "components"))
st.title("🖊️ Birlikte Çiz")
st.caption("Bir görsel yükleyin, oda kodunu paylaşın ve aynı tuval üzerinde birlikte çalışın.")
with st.sidebar:
    st.header("Bağlantı")
    room = st.text_input("Oda kodu", value=st.query_params.get("oda", "oda-1"), max_chars=48)
    room = re.sub(r"[^a-zA-Z0-9_-]", "", room) or "oda-1"
    st.query_params["oda"] = room
    st.caption("Diğer kişi de bu uygulama adresini açıp aşağıdaki oda kodunu girmeli:")
    st.code(room, language=None)
supabase_url = os.getenv("SUPABASE_URL", "").strip()
supabase_key = os.getenv("SUPABASE_ANON_KEY", "").strip()
if not supabase_url or not supabase_key:
    st.info("Supabase bilgileri arayüzden girilmez. Proje klasöründeki .env dosyasına SUPABASE_URL ve SUPABASE_ANON_KEY değerlerini ekleyip uygulamayı yeniden başlatın.")
    st.stop()
left, right = st.columns([3, 1])
with right:
    uploaded = st.file_uploader("Görsel yükle", type=["png", "jpg", "jpeg", "webp"])
    if uploaded:
        st.session_state["pending_image"] = "data:" + uploaded.type + ";base64," + base64.b64encode(uploaded.getvalue()).decode("ascii")
    color_names = {"Siyah": "#000000", "Mavi": "#1976d2", "Yeşil": "#2e7d32", "Kırmızı": "#e53935"}
    selected_color = st.radio("Kalem rengi", list(color_names), horizontal=True)
    color = color_names[selected_color]
    width = st.slider("Kalem kalınlığı", 1, 24, 4)
    if st.button("Tuvali temizle", key="clear_" + room):
        st.session_state["clear_signal"] = st.session_state.get("clear_signal", 0) + 1
with left:
    draw_canvas(supabaseUrl=supabase_url.rstrip("/"), supabaseKey=supabase_key, room=room,
        image=st.session_state.get("pending_image", ""), color=color, strokeWidth=width,
        clearSignal=st.session_state.get("clear_signal", 0), height=650, key="canvas_" + room, default=None)
