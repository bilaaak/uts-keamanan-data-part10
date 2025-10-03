import streamlit as st
import base64
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from PIL import Image
import io

st.set_page_config(page_title="UTS Keamanan Data", page_icon="🔐", layout="wide")

# ================== CSS ==================
st.markdown("""
    <style>
        body {
            background: linear-gradient(135deg, #fdfbfb 0%, #ebedee 100%);
        }
        .petal {
            position: fixed;
            top: -50px;
            font-size: 25px;
            animation-name: fall;
            animation-timing-function: linear;
        }
        @keyframes fall {
            0% {transform: translateY(-50px) rotate(0deg); opacity: 1;}
            100% {transform: translateY(110vh) rotate(360deg); opacity: 0;}
        }
        .encrypt-btn > button {
            background-color: #4CAF50 !important;
            color: white !important;
            font-weight: bold;
            border-radius: 8px;
            width: 100%;
        }
        .decrypt-btn > button {
            background-color: #2196F3 !important;
            color: white !important;
            font-weight: bold;
            border-radius: 8px;
            width: 100%;
        }
        .copy-btn > button {
            background-color: #FF9800 !important;
            color: white !important;
            font-weight: bold;
            border-radius: 8px;
            width: 100%;
        }
        .stTabs [data-baseweb="tab-list"] {
            gap: 2rem;
            justify-content: center;
        }
    </style>
""", unsafe_allow_html=True)

# Efek kelopak jatuh
st.markdown("""
    <script>
        const emojis = ['🌸','🍃','🌼','🌺','🍂'];
        for (let i = 0; i < 15; i++) {
            let petal = document.createElement('div');
            petal.className = 'petal';
            petal.innerText = emojis[Math.floor(Math.random() * emojis.length)];
            petal.style.left = Math.random() * 100 + 'vw';
            petal.style.animationDuration = 5 + Math.random() * 5 + 's';
            petal.style.animationDelay = Math.random() * 5 + 's';
            document.body.appendChild(petal);
        }
    </script>
""", unsafe_allow_html=True)

# ================== TAB UTAMA ==================
tab_aes, tab_stegano = st.tabs(["🌸 Kasus 1: AES", "🌺 Kasus 4: Steganografi"])

# ================== KASUS 1: AES ==================
with tab_aes:
    st.header("🔐 AES Enkripsi & Dekripsi (EAX Mode)")

    sub_tab1, sub_tab2 = st.tabs(["📝 Enkripsi", "🧩 Dekripsi"])

    # Enkripsi
    with sub_tab1:
        plaintext = st.text_area("Plaintext")
        key = st.text_input("Kunci (Base64)", placeholder="Biarkan kosong untuk generate otomatis")

        if st.button("Enkripsi", key="enc", use_container_width=True):
            if not plaintext:
                st.warning("Isi pesan dulu ya 🌸")
            else:
                if not key:
                    key_bytes = get_random_bytes(16)
                    key = base64.b64encode(key_bytes).decode()
                    st.info(f"🔑 Kunci baru:\n```\n{key}\n```")
                else:
                    key_bytes = base64.b64decode(key)
                cipher = AES.new(key_bytes, AES.MODE_EAX)
                ciphertext, tag = cipher.encrypt_and_digest(plaintext.encode())
                combined = cipher.nonce + tag + ciphertext
                encrypted_b64 = base64.b64encode(combined).decode()
                st.success("✅ Pesan berhasil dienkripsi")
                st.code(encrypted_b64)

    # Dekripsi
    with sub_tab2:
        cipher_input = st.text_area("Ciphertext (Base64)")
        key_input = st.text_input("Kunci Dekripsi (Base64)")

        if st.button("Dekripsi", key="dec", use_container_width=True):
            try:
                key_bytes = base64.b64decode(key_input)
                data = base64.b64decode(cipher_input)
                nonce, tag, ciphertext = data[:16], data[16:32], data[32:]
                cipher = AES.new(key_bytes, AES.MODE_EAX, nonce=nonce)
                decrypted = cipher.decrypt_and_verify(ciphertext, tag)
                st.success("✅ Pesan berhasil didekripsi")
                st.code(decrypted.decode())
            except Exception as e:
                st.error(f"❌ Gagal dekripsi: {e}")

# ================== KASUS 4: STEGANOGRAFI ==================
with tab_stegano:
    st.header("🖼 Steganografi - Sisip & Ekstrak Pesan")

    sub_tab3, sub_tab4 = st.tabs(["📥 Sisip Pesan", "📤 Ekstrak Pesan"])

    # Sisip pesan
    with sub_tab3:
        img_file = st.file_uploader("Pilih gambar", type=["png", "jpg", "jpeg"])
        secret_msg = st.text_area("Pesan rahasia yang akan disisipkan")

        if img_file and st.button("Sisipkan Pesan", key="embed_btn", use_container_width=True):
            img = Image.open(img_file).convert("RGB")
            encoded = img.copy()
            binary_msg = ''.join(format(ord(c), '08b') for c in secret_msg) + '1111111111111110'  # terminator
            pixels = encoded.load()
            idx = 0
            for y in range(encoded.height):
                for x in range(encoded.width):
                    if idx < len(binary_msg):
                        r, g, b = pixels[x, y]
                        r = (r & ~1) | int(binary_msg[idx])
                        pixels[x, y] = (r, g, b)
                        idx += 1
            buf = io.BytesIO()
            encoded.save(buf, format="PNG")
            st.download_button("💾 Download Gambar Rahasia", buf.getvalue(), file_name="encoded.png", mime="image/png")
            st.success("✅ Pesan berhasil disisipkan ke dalam gambar!")

    # Ekstrak pesan
    with sub_tab4:
        encoded_file = st.file_uploader("Pilih gambar yang mengandung pesan", type=["png"])
        if encoded_file and st.button("Ekstrak Pesan", key="extract_btn", use_container_width=True):
            img = Image.open(encoded_file).convert("RGB")
            pixels = img.load()
            bits = ""
            for y in range(img.height):
                for x in range(img.width):
                    r, g, b = pixels[x, y]
                    bits += str(r & 1)
            chars = [bits[i:i+8] for i in range(0, len(bits), 8)]
            message = ""
            for c in chars:
                if c == '11111111' or c == '11111110':
                    break
                message += chr(int(c, 2))
            st.success("✅ Pesan berhasil diekstrak")
            st.code(message)
