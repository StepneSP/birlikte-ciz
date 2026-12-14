import base64
import hashlib
import io
import os
import re
import uuid
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components
from dotenv import load_dotenv
from PIL import Image, ImageOps

ROOT = Path(__file__).parent
load_dotenv(ROOT / ".env")


def setting(name: str) -> str:
    try:
        value = st.secrets.get(name, "")
    except Exception:
        value = ""
    return str(value or os.getenv(name, "")).strip()


def prepare_image(uploaded_file) -> tuple[str, str, str]:
    raw = uploaded_file.getvalue()
    digest = hashlib.sha256(raw).hexdigest()
    with Image.open(io.BytesIO(raw)) as source:
        image = ImageOps.exif_transpose(source)
        image.thumbnail((2400, 2400), Image.Resampling.LANCZOS)
        if image.mode in ("RGBA", "LA") or "transparency" in image.info:
            rgba = image.convert("RGBA")
            background = Image.new("RGB", rgba.size, "white")
            background.paste(rgba, mask=rgba.getchannel("A"))
            image = background
        else:
            image = image.convert("RGB")
        output = io.BytesIO()
        image.save(output, format="JPEG", quality=82, optimize=True, progressive=True)
    data_url = "data:image/jpeg;base64," + base64.b64encode(output.getvalue()).decode("ascii")
    return data_url, digest, uuid.uuid4().hex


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

supabase_url = setting("SUPABASE_URL")
supabase_key = setting("SUPABASE_ANON_KEY")
if not supabase_url or not supabase_key:
    st.info("Supabase bilgilerini yerelde .env dosyasına; Streamlit Cloud'da uygulama Secrets ayarlarına ekleyin.")
    st.stop()

left, right = st.columns([3, 1])
with right:
    uploaded = st.file_uploader(
        "Görsel yükle", type=["png", "jpg", "jpeg", "webp"],
        max_upload_size=20, key="image_upload_" + room,
    )
    if uploaded:
        raw_digest = hashlib.sha256(uploaded.getvalue()).hexdigest()
        if raw_digest != st.session_state.get("processed_upload_digest"):
            try:
                image_data, raw_digest, image_revision = prepare_image(uploaded)
                st.session_state["pending_image"] = image_data
                st.session_state["pending_image_revision"] = image_revision
                st.session_state["processed_upload_digest"] = raw_digest
            except Exception as exc:
                st.error(f"Görsel işlenemedi: {exc}")
    color_names = {"Siyah": "#000000", "Mavi": "#1976d2", "Yeşil": "#2e7d32", "Kırmızı": "#e53935"}
    selected_color = st.radio("Kalem rengi", list(color_names), horizontal=True)
    color = color_names[selected_color]
    width = st.slider("Kalem kalınlığı", 1, 24, 4)
    if st.button("Tuvali temizle", key="clear_" + room):
        st.session_state["clear_signal"] = st.session_state.get("clear_signal", 0) + 1

with left:
    component_value = draw_canvas(
        supabaseUrl=supabase_url.rstrip("/"),
        supabaseKey=supabase_key,
        room=room,
        image=st.session_state.get("pending_image", ""),
        imageRevision=st.session_state.get("pending_image_revision", ""),
        color=color,
        strokeWidth=width,
        clearSignal=st.session_state.get("clear_signal", 0),
        height=650,
        key="canvas_" + room,
        default=None,
    )
    if (isinstance(component_value, dict)
            and component_value.get("event") == "image_saved"
            and component_value.get("revision") == st.session_state.get("pending_image_revision")):
        st.session_state.pop("pending_image", None)
        st.session_state.pop("pending_image_revision", None)

