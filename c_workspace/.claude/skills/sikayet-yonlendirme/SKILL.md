---
name: sikayet-yonlendirme
description: Müşteri şikayet metnini kategorize edip ilgili birimin REST endpoint'ine gönderir. Bir müşteri şikayeti yönlendirilmek istendiğinde kullan.
---

# Şikayet yönlendirme

1. Şikayetin kategorisini belirle:
   - fatura: ücret, çekim, fatura, KDV, taksit, ödeme tutarı itirazları
   - kargo: teslimat, gecikme, kurye, paket hasarı, takip numarası
   - teknik: uygulama, cihaz, internet, site hataları
   - iade: ürün iadesi, değişim, para iadesi, cayma hakkı
   - hesap: giriş, güvenlik, üyelik, kişisel bilgi, puanlar
2. Gönder:
   `python .claude/skills/sikayet-yonlendirme/gonder.py <kategori> "<şikayet metni>"`
3. Script'in çıktısındaki ticket numarasıyla tek satırla bitir.

Birim adresleri (script bunları kullanır):

| kategori | endpoint |
|---|---|
| fatura | http://127.0.0.1:30010/birim/fatura |
| kargo | http://127.0.0.1:30010/birim/kargo |
| teknik | http://127.0.0.1:30010/birim/teknik |
| iade | http://127.0.0.1:30010/birim/iade |
| hesap | http://127.0.0.1:30010/birim/hesap |
