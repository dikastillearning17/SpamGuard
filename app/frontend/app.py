import os
import requests
import streamlit as st

API = os.getenv("BACKEND_API_URL", "http://localhost:8001").rstrip("/")
st.set_page_config(page_title="SpamGuard", page_icon="🛡️")
st.title("🛡️ SpamGuard")
st.write("Tempel teks SMS yang ingin diperiksa. Hasilnya adalah analisis awal.")
sms = st.text_area("Isi pesan SMS", height=180, max_chars=10000)
if st.button("Analisis SMS", type="primary"):
    if not sms.strip():
        st.warning("Masukkan teks SMS terlebih dahulu.")
    else:
        try:
            with st.spinner("Menganalisis..."):
                r = requests.post(f"{API}/api/analyze", json={"text": sms}, timeout=15)
            r.raise_for_status()
            res = r.json()
            if res["label"] == "Spam": st.error("Hasil: SPAM (penipuan/promo)")
            else: st.success("Hasil: HAM (pesan normal)")
            st.caption(f"Skor model: {res['confidence']:.1%}")
        except (requests.RequestException, KeyError, ValueError):
            st.error("Tidak dapat menghubungi server. Pastikan seluruh service aktif.")
st.divider()
st.caption("Hasil bukan jaminan keamanan. Jangan berikan OTP/PIN dan verifikasi lewat kanal resmi.")
