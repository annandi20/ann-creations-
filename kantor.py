import os, json, time, requests

KEY = os.environ['GEMINI_API_KEY']
MODELS = ['gemini-flash-latest', 'gemini-flash-lite-latest']
URL = 'https://generativelanguage.googleapis.com/v1beta/models/{}:generateContent'
NL = chr(10)

TEMA = [
    'Video pertama saya dengan HP kentang: gagal atau berhasil?',
    'Cara mencari ide konten dari hal-hal kecil di jalanan',
    'Belajar edit video gratis lewat HP',
    'Kenalan dengan affiliate: apa itu dan mulai dari mana',
    'Bikin buku digital pertama dari pengalaman sendiri',
    'Investasi modal 10 ribu pertama: pelajaran awal',
    'Mengatur waktu: bikin konten kurang dari 1 jam sehari',
    'Tetap konsisten walau penontonnya masih sepi',
]
KONTEKS = ('Seri animasi pendek Ojol Jadi Konten Kreator. Tokoh: bapak ojol 10 tahun, pemula, '
    'belajar bikin konten, affiliate, buku digital, dan investasi modal kecil dari nol. '
    'Gaya: santai, bahasa Indonesia sehari-hari, sudut pandang saya (si ojol), jujur apa adanya. '
    'Jangan pakai kata pangkalan. Jangan mengarang angka penghasilan dan jangan menjanjikan untung.')
BUTUH = {'pembuka': 2, 'cerita': 3, 'hp': 2, 'daftar': 3, 'obrolan': 3, 'penutup': 2}
WAJIB = {'cerita': ['tempat'], 'hp': ['tag1', 'tag2', 'layar'], 'daftar': ['judul', 'kartu'],
         'obrolan': ['b1', 'b2', 'b3'], 'penutup': ['episode', 'l1', 'l2', 'ajakan']}


def agen(peran, tugas):
    body = {'contents': [{'parts': [{'text': peran + NL + NL + tugas}]}]}
    r = None
    for model in MODELS:
        for _ in range(2):
            r = requests.post(URL.format(model), params={'key': KEY}, json=body, timeout=120)
            if r.status_code == 200:
                return r.json()['candidates'][0]['content']['parts'][0]['text']
            time.sleep(20)
    raise SystemExit('Gemini gagal: ' + r.text[:300])


def valid(d):
    a = d['adegan']
    if 'judul' not in d or [s['tipe'] for s in a] != list(BUTUH):
        return False
    for s in a:
        if len(s['kalimat']) != BUTUH[s['tipe']]:
            return False
        for k in WAJIB.get(s['tipe'], []):
            if k not in s:
                return False
    return len(a[2]['layar']) == 3 and len(a[3]['kartu']) == 3


os.makedirs('hasil', exist_ok=True)
CEK = 'hasil/episode.txt'
ep = int(open(CEK).read()) if os.path.exists(CEK) else 2
open(CEK, 'w').write(str(ep + 1))
tema = TEMA[(ep - 2) % len(TEMA)]

# Agen 1: penulis naskah
naskah = agen(KONTEKS, 'Tulis naskah Episode ' + str(ep) + ' dengan tema: ' + tema + '. '
    'Format: tepat 6 bagian, tiap bagian diawali BAGIAN 1:, BAGIAN 2:, dst, lalu kalimat satu per baris. '
    'Jumlah kalimat per bagian berurutan: 2, 3, 2, 3, 3, 2. Tiap kalimat maksimal 90 karakter. '
    'Isi bagian: 1 pembuka dan perkenalan episode; 2 suasana pagi dan tempat; '
    '3 masalah atau hal yang dilihat di layar HP; 4 tiga poin inti atau langkah; '
    '5 obrolan dengan dua teman (teman heran atau meledek, si ojol menjawab); '
    '6 penutup dan ajakan ke episode berikutnya. Hanya naskahnya.')

# Agen 2: editor
naskah = agen('Kamu editor naskah video short yang teliti.',
    'Rapikan naskah ini: ejaan, kalimat bertele-tele, dan pastikan tidak ada kata pangkalan. '
    'Pertahankan 6 bagian dengan jumlah kalimat 2, 3, 2, 3, 3, 2 dan tiap kalimat maksimal 90 karakter. '
    'Hanya naskah akhirnya.' + NL + NL + naskah)

CONTOH = {
    'judul': 'judul episode, maks 14 huruf kapital',
    'jam': '05:30 AM',
    'adegan': [
        {'tipe': 'pembuka', 'kalimat': ['kalimat 1 bagian 1', 'kalimat 2 bagian 1']},
        {'tipe': 'cerita', 'tempat': 'nama tempat, maks 14 huruf kapital', 'kalimat': ['3 kalimat bagian 2']},
        {'tipe': 'hp', 'tag1': 'maks 12 huruf kapital', 'tag2': 'maks 22 huruf kapital',
         'layar': ['maks 18 karakter', 'maks 18 karakter', 'maks 18 karakter'], 'kalimat': ['2 kalimat bagian 3']},
        {'tipe': 'daftar', 'judul': 'maks 18 huruf kapital',
         'kartu': [['judul maks 24 karakter', 'keterangan maks 32 karakter']], 'kalimat': ['3 kalimat bagian 4']},
        {'tipe': 'obrolan', 'b1': ['baris maks 16 karakter', 'baris maks 16 karakter'], 'b2': ['maks 10 karakter'],
         'b3': ['baris maks 14 karakter', 'baris maks 14 karakter'], 'kalimat': ['3 kalimat bagian 5']},
        {'tipe': 'penutup', 'episode': 'EPISODE ' + str(ep), 'l1': 'maks 24 karakter', 'l2': 'maks 24 karakter',
         'ajakan': 'maks 34 karakter', 'kalimat': ['2 kalimat bagian 6']},
    ],
}

# Agen 3: sutradara (naskah jadi data adegan)
data = None
for _ in range(3):
    teks = agen('Kamu sutradara animasi.',
        'Ubah naskah ini menjadi JSON dengan bentuk persis seperti contoh. Ganti teks petunjuk dengan isi dari naskah, '
        'kalimat diambil apa adanya dari naskah, kartu berisi tepat 3 pasangan, layar berisi tepat 3 teks. '
        'Jawab hanya JSON valid tanpa penjelasan dan tanpa format markdown.' + NL + NL
        + 'Contoh bentuk:' + NL + json.dumps(CONTOH, ensure_ascii=False) + NL + NL + 'Naskah:' + NL + naskah)
    try:
        d = json.loads(teks[teks.find('{'):teks.rfind('}') + 1])
        if valid(d):
            data = d
            break
    except Exception:
        pass
if not data:
    raise SystemExit('Format dari sutradara tidak valid')
data['seri'] = 'SERIAL: OJOL JADI KONTEN KREATOR'
data.setdefault('jam', '05:30 AM')

html = open('template.html', encoding='utf-8').read()
js = json.dumps(data, ensure_ascii=False).replace('</', '<' + chr(92) + '/')
nama = 'hasil/episode-' + str(ep)
open(nama + '.html', 'w', encoding='utf-8').write(html.replace('__DATA__', js))
open(nama + '.txt', 'w', encoding='utf-8').write('Episode ' + str(ep) + ': ' + tema + NL + NL + naskah)
print('selesai: episode', ep)
