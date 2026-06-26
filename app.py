from flask import Flask, render_template, request, jsonify
import datetime
import subprocess
import webbrowser
import requests
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

app = Flask(__name__)

API_KEY = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=API_KEY)

def dapatkan_cuaca(kota):
    try:
        url = f"https://wttr.in/{kota}?format=%C+%t"
        respon = requests.get(url)
        return respon.text.strip()
    except:
        return "Gagal terhubung ke server cuaca."

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/proses', methods=['POST'])
def proses_perintah():
    data = request.json
    perintah = data.get('perintah', '').lower().strip()
    respon_jarvis = ""

    if "jam berapa" in perintah or "waktu" in perintah:
        waktu_sekarang = datetime.datetime.now().strftime("%H:%M:%S")
        respon_jarvis = f"Sekarang jam {waktu_sekarang}, Bos."

    elif "buka " in perintah and (" .com" in perintah or any(x in perintah for x in ["google", "youtube", "facebook", "instagram", "twitter", "github", "spotify"])):
        nama_web = perintah.replace("buka ", "").strip()
        if not nama_web.endswith(".com") and not nama_web.endswith(".co.id"):
            url = f"https://{nama_web}.com"
        else:
            url = f"https://{nama_web}"
        webbrowser.open(url)
        respon_jarvis = f"Siap Bos, membuka {nama_web} di browser!"

    elif "jalankan " in perintah or "buka aplikasi " in perintah:
        nama_aplikasi = perintah.replace("jalankan ", "").replace("buka aplikasi ", "").strip()
        try:
            if not nama_aplikasi.endswith(".exe"):
                eksekusi = f"{nama_aplikasi}.exe"
            else:
                eksekusi = nama_aplikasi
            subprocess.Popen(eksekusi)
            respon_jarvis = f"Berhasil menjalankan aplikasi {nama_aplikasi}, Bos!"
        except:
            respon_jarvis = f"Gagal membuka aplikasi '{nama_aplikasi}'."

    elif "cuaca di" in perintah:
        kota = perintah.replace("cuaca di", "").strip()
        respon_jarvis = f"Kondisi di {kota} saat ini: {dapatkan_cuaca(kota)}"

    else:
        try:
            prompt_custom = f"Kamu adalah JARVIS, asisten AI yang cerdas, asyik, lucu, dan selalu memanggil user dengan sebutan 'Bos'. Jawablah pertanyaan ini dengan singkat, padat, jelas, dan santai dalam maksimal 3 kalimat: {perintah}"
            response = client.models.generate_content(
                model='gemini-2.5-flash',
                contents=prompt_custom,
            )
            respon_jarvis = response.text
        except Exception as e:
            print("Error AI:", e) 
            respon_jarvis = "Aduh Bos, otak AI saya sedang mengalami gangguan koneksi."

    return jsonify({"respon": respon_jarvis})

if __name__ == '__main__':
    app.run(debug=True)