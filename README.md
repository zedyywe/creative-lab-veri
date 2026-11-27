# Creative Lab — içerik verisi

`lab.json`, Creative Lab panelinin ve Avcılar tablet uygulamasının güncel içerik verisidir.

- **Bulut görevi (her saat, bilgisayar kapalıyken de):** var olan markalara yeni içerik ekler → `python3 lab.py tazele yeni.json` → push.
- **Masaüstü görevi (bilgisayar açıkken):** buradaki yenilikleri masaüstü paneline çeker (`esitle`), yeni markaları araştırır ve sonucu buraya geri yükler.
- **Tablet uygulaması:** bu dosyayı `raw.githubusercontent.com` üzerinden çeker.

Elle düzenlemeyin. Kayıtlar silinmez, sadece eklenir.
