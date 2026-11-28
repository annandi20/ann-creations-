import os, re, time, datetime, requests

KEY = os.environ["GEMINI_API_KEY"]
MODEL = "gemini-flash-lite-latest"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"

def agen(peran, tugas):
    body = {"contents": [{"parts": [{"text": peran + "\n\n" + tugas}]}]}
    for _ in range(3):
        r = requests.post(URL, params={"key": KEY}, json=body, timeout=120)
        if r.status_code == 200:
            return r.json()["candidates"][0]["content"]["parts"][0]["text"]
        time.sleep(30)
    raise SystemExit("Gemini gagal: " + r.text[:300])

# Agen 1: penulis naskah
naskah = agen(
    "Kamu penulis naskah konten short fakta unik dan sejarah dunia dalam bahasa Indonesia.",
    "Tulis satu naskah narasi sekitar 12 kalimat pendek tentang satu fakta unik atau sejarah dunia yang menarik. Hanya naskahnya saja.",
)

# Agen 2: editor
naskah = agen(
    "Kamu editor naskah video short yang teliti.",
    "Rapikan naskah ini: perbaiki ejaan, buang bagian bertele-tele, pastikan faktanya wajar dan tidak mengarang. Hanya naskah akhirnya.\n\n" + naskah,
)

# Agen 3: animator
kode = agen(
    "Kamu animator yang menulis satu file HTML canvas vertikal 9:16 (1080x1920) tanpa library luar.",
    "Buat animasi kartun datar dengan subtitle yang menampilkan naskah ini kalimat demi kalimat, total sekitar 60 detik, loop berhenti di akhir. Jawab hanya dengan kode HTML lengkap.\n\n" + naskah,
)

m = re.search(r"```(?:html)?\s*(.*?)```", kode, re.S)
html = m.group(1) if m else kode

nama = datetime.datetime.utcnow().strftime("%Y%m%d-%H%M")
os.makedirs("hasil", exist_ok=True)
open(f"hasil/{nama}.html", "w", encoding="utf-8").write(html)
open(f"hasil/{nama}.txt", "w", encoding="utf-8").write(naskah)
print("selesai:", nama)
