from flask import Flask, request, render_template_string
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import threading
import time
import os

app = Flask(__name__)

# --- GÖRÜNÜM (HTML/CSS) ---
HTML_SAYFASI = """
<!DOCTYPE html>
<html lang="tr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Tarih Koçu v1.0</title>
    <style>
        body { font-family: 'Segoe UI', sans-serif; background: #eef2f3; display: flex; justify-content: center; align-items: center; height: 100vh; margin: 0; }
        .panel { background: white; padding: 2rem; border-radius: 12px; box-shadow: 0 8px 30px rgba(0,0,0,0.12); width: 100%; max-width: 380px; text-align: center; }
        h2 { color: #2c3e50; margin-bottom: 1.5rem; letter-spacing: -0.5px; }
        input, button { width: 100%; padding: 12px; margin: 8px 0; border: 1px solid #e1e4e8; border-radius: 8px; font-size: 14px; box-sizing: border-box; }
        input:focus { border-color: #007bff; outline: none; }
        button { background: #007bff; color: white; border: none; font-weight: 600; cursor: pointer; transition: 0.2s; }
        button:hover { background: #0056b3; transform: translateY(-1px); }
        .not { font-size: 0.8rem; color: #888; margin-top: 1rem; }
    </style>
</head>
<body>
    <div class="panel">
        <h2>🏛️ Tarih Koçu</h2>
        <form action="/kur" method="post">
            <input type="text" name="konu" placeholder="Hatırlatılacak Konu (Örn: Islahat Fermanı)" required>
            <input type="email" name="email" placeholder="E-posta Adresin" required>
            <input type="number" name="adet" placeholder="Kaç Kere Hatırlatayım?" required>
            <input type="number" name="saat" placeholder="Kaç Saat Boyunca?" step="any" required>
            <button type="submit">🚀 Görevi Başlat</button>
        </form>
        <p class="not">İpucu: Hızlı test için süreye <b>0.005</b> yazabilirsin.</p>
    </div>
</body>
</html>
"""

# --- MAİL MOTORU (GÜVENLİ PORT 465) ---
def mail_gonder(konu, email, kacinci_mail):
    try:
        gonderen = os.environ.get("MAIL_USER")
        sifre = os.environ.get("MAIL_PASS") # 16 Haneli Uygulama Şifresi Buraya Gelecek

        if not gonderen or not sifre:
            print("HATA: Şifre veya mail adresi eksik!")
            return

        msg = MIMEMultipart()
        msg['From'] = "Tarih Koçu"
        msg['To'] = email
        msg['Subject'] = f"⏳ Hatırlatma #{kacinci_mail}: {konu}"

        govde = f"""
        <div style="font-family: sans-serif; padding: 20px; border-left: 4px solid #007bff; background: #f9f9f9;">
            <h2 style="color: #2c3e50; margin-top:0;">{konu}</h2>
            <p>Merhaba! Bu, ayarladığın <b>{kacinci_mail}.</b> hatırlatma.</p>
            <p>Çalışmalarında başarılar! Unutma, tarih tekerrürden ibarettir.</p>
            <br>
            <small><i>Tarih Koçu Sistemi</i></small>
        </div>
        """
        msg.attach(MIMEText(govde, 'html'))

        # SSL Bağlantısı (En güvenlisi)
        server = smtplib.SMTP_SSL('smtp.gmail.com', 465)
        server.login(gonderen, sifre)
        server.send_message(msg)
        server.quit()
        print(f"BAŞARILI: Mail gönderildi -> {kacinci_mail}")
    except Exception as e:
        print(f"MAIL HATASI: {e}")

# --- ZAMANLAYICI ---
def zamanlayiciyi_baslat(konu, email, adet, sure_saat):
    toplam_dakika = sure_saat * 60
    if adet > 1:
        aralik = toplam_dakika / (adet - 1)
    else:
        aralik = 0

    for i in range(adet):
        mail_gonder(konu, email, i+1)
        if i < adet - 1:
            time.sleep(aralik * 60)

@app.route('/')
def ana_sayfa():
    return render_template_string(HTML_SAYFASI)

@app.route('/kur', methods=['POST'])
def kur():
    konu = request.form.get('konu')
    email = request.form.get('email')
    try:
        adet = int(request.form.get('adet'))
        saat = float(request.form.get('saat'))
    except:
        return "Lütfen geçerli sayılar girin."

    t = threading.Thread(target=zamanlayiciyi_baslat, args=(konu, email, adet, saat))
    t.start()

    return f"""
    <div style="text-align: center; font-family: sans-serif; margin-top: 50px;">
        <h1 style="color: #27ae60;">✅ Görev Alındı!</h1>
        <p><b>{konu}</b> konusu işleniyor. İlk mail yola çıktı bile.</p>
        <a href="/" style="color: #007bff;">Geri Dön</a>
    </div>
    """

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)