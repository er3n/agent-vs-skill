# Yayın metinleri

## Başlık
Claude "Agentlar Öldü" DEMEDİ (Hadi Doğrusunu Görelim)

Yedek: Claude "Agentlar Öldü" DEMEDİ (Ölçtüm)

## Thumbnail
- Büyük yazı: **278x TOKEN** (ölçülen, ağırlıksız; "111x PAHALI" da olur ama o benim ağırlıklarımla hesap)
- Küçük yazı: "agent öldü mü?"
- Solda "AGENT" yazılı bir kutu, üstünde kırmızı çarpı; çarpının üstü karalanmış (yani öldü demedi).
- Arka plan koyu, yazılar sarı/beyaz; yüzün varsa sağda şaşkın değil, "hadi bakalım" ifadesi.

## YouTube yükleme notları
- "Değiştirilmiş veya sentetik içerik" kutusunu işaretle: sunucu (yüz ve ses) yapay zekayla üretildi, gerçek bir kişi değil.
- Altyazı: `video/build/out/video.srt` dosyasını Türkçe altyazı olarak yükle.
- Thumbnail: `video/build/out/thumbnail.png` (YouTube 2 MB sınırı: 1280x720 JPG'ye çevir; özel küçük resim için kanalda telefon doğrulaması gerekir).

## Açıklama

Son bir haftada "Anthropic agentları öldürdü" diyen bir video dalgası çıktı. Hepsi 2025 sonundaki tek bir
konferans konuşmasına dayanıyor: "Don't Build Agents, Build Skills Instead" (Barry Zhang ve Mahesh Murag, Anthropic).

Bu videoda konuşmanın gerçekte ne dediğine bakıyor ve iddiayı ölçüyorum: aynı müşteri şikayeti yönlendirme işini
üç yolla, aynı modelle, 50 kere yaptırdım.

A. Sabit akış: tek LLM çağrısı, isteği kod atıyor
B. Özel agent: kendi küçük döngüm, isteği model atıyor
C. Genel agent + skill: Claude Code ve bir skill klasörü

Sonuç: üçü de 50 şikayetin 46-48'ini doğru yönlendirdi. Skill'li genel agent bunun için düz bir LLM çağrısından
278 kat fazla token okudu ve 12 kat yavaş kaldı. Skill kötü değil; bu iş onun işi değil.

Ölçüm notu: üçü de aynı yerel modelle (Qwen4-35B-A3B, llama.cpp) koştu; Claude Code da o modele bağlandı.
Token ve tur sayıları mimariden gelir, süreler benim ekran kartıma özel.

Kod, loglar ve sonuçlar: https://github.com/er3n/agent-vs-skill

Sunucu, ses ve müzik yapay zekayla üretildi (MiniMax H3, Chatterbox, ACE-Step); ölçümler gerçek.

00:00 Viral iddia
00:53 Konuşma gerçekte ne dedi
01:43 Agent ne, skill ne
03:12 Yarış: A, B, C
04:45 Sonuçlar
05:49 Skill'in gizli turu
06:50 Prompt injection
07:55 Hacim hesabı
08:24 Sonuç

#claude #aiagent #skills #anthropic #yapayzeka
