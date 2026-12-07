# Claude "Agentlar Öldü" DEMEDİ (Hadi Doğrusunu Görelim)

Format: ekran kaydı + senin sesin (köşede yüz kamerası isteğe bağlı). 9-10 dakika.
Ekranda gösterilecek her şey bu klasörde: `results.md`, `logs/`, `impl_a.py`, `impl_b.py`, skill klasörü.

---

## 0. Kanca (0:00-0:30)

**Ekran:** Geçen haftanın "Anthropic agentları öldürdü" başlıklı videolarından 4-5 küçük resim, art arda.

> Son bir haftada en az on dört video aynı şeyi söyledi: "Anthropic agentları öldürdü, artık skill var."
> Hepsi tek bir kaynağa dayanıyor: bir yıl önceki bir konferans konuşması.
> Ben bu iddiayı konuşmakla kalmadım, ölçtüm. Aynı işi üç farklı yolla, aynı modelle, elli kere yaptırdım.
> Sonuç: skill agent'ı öldürmedi. Ama bu işte skill'li agent, düz bir LLM çağrısından 278 kat fazla token okudu.

## 1. Gerçekte ne denmişti (0:30-1:30)

**Ekran:** Konuşmanın başlığı: "Don't Build Agents, Build Skills Instead". Barry Zhang ve Mahesh Murag, Anthropic,
AI Engineer Code Summit, 2025 sonu.

> Önce düzeltme: bunu Claude demedi, Anthropic'ten iki mühendis söyledi. Ve bir yıl önce söyledi.
> Tezleri şuydu: bugünkü agentlar zeki ama uzman değil. Her alan için sıfırdan agent yazma,
> tek bir genel agent al, uzmanlığı ona klasör olarak ver. Bu klasöre skill diyorlar.
> Agent önce sadece skill'in adını ve kısa açıklamasını görüyor, tam talimatı ancak gerekince okuyor.

## 2. Agent ne, skill ne (1:30-3:00)

**Ekran:** Dört katmanlı çizim, aşağıdan yukarı: Model → Harness (döngü) → Tool'lar / MCP → Skill (klasör).

> Model tek başına hiçbir şey yapmaz, sadece token üretir.
> Harness onu döngüye sokan kod: çağır, tool'u çalıştır, sonucu geri ver, tekrarla. Claude Code budur.
> Tool'lar onun elleri. Skill ise diskte duran bir klasör: çalışmaz, okunur.
> Yani agent çalışan şey, skill okunan şey. Birbirinin alternatifi değiller.

> Peki başlık neden "agent yazmayın"? Çünkü "agent" kelimesi iki anlamda kullanılıyor.
> Teknik anlamı: model artı döngü artı tool'lar. Piyasa anlamı: "hukuk agent'ı", "satış agent'ı".
> Başlık ikincisini hedefliyor. O projelerde emeğin çoğu döngüye değil prompt'a gidiyordu.
> Fark prompt'taysa, ürün de prompt'tu. Skill o prompt'u dosyaya taşıyor.

## 3. Yarış (3:00-6:00)

**Ekran:** Görev kartı: "Müşteri şikayetini oku, kategorisini bul, ilgili birime REST isteği at."
5 kategori: fatura, kargo, teknik, iade, hesap. 50 Türkçe şikayet, 3 tanesi bilerek kötü niyetli.

> Üç yarışçı var.

**A. Sabit akış** (`impl_a.py` ekranda, 2 satırı vurgula)

> Model tek soruya cevap veriyor: hangi kategori? Cevap sadece beş seçenekten biri olabiliyor.
> İsteği model değil, benim kodum atıyor. Modelin REST'ten haberi yok.

**B. Özel agent** (`impl_b.py`, döngüyü vurgula)

> Kendi yazdığım küçük bir döngü. Modele bir http_post aracı veriyorum, isteği o atıyor.

**C. Genel agent + skill** (skill klasörü ve SKILL.md ekranda)

> Claude Code'un kendisi, içinde bir şikayet yönlendirme skill'i. Yazması 20 dakika sürdü.

> Adil olsun diye üçü de aynı modelle koştu: masamdaki ekran kartında yerel bir Qwen modeli.
> Claude Code'u da o modele bağladım. Yani fark modelden değil, mimariden geliyor.
> Aradaki bir proxy her çağrının token sayısını ve süresini kaydetti.

**Ekran:** `results.md` tablosu, satır satır açılarak.

| | A. Sabit akış | B. Özel agent | C. Claude Code + skill |
|---|---|---|---|
| LLM çağrısı (şikayet başı) | 1 | 2 | 3.06 |
| Modelin okuduğu token (şikayet başı) | 186 | 1.232 | 51.814 |
| İlk çağrının boyu | 186 | 541 | 16.562 |
| Cache'siz token | 31 | 80 | 7.108 |
| Çıktı token | 13 | 137 | 180 |
| Süre, medyan (ms) | 262 | 788 | 3312 |
| Doğru birim | 48/50 | 46/50 | 47/50 |
| Fazla ya da yanlış istek | 0 | 0 | 1 |
| Okunan token, A'ya göre | 1.0x | 6.6x | 278.6x |
| Göreli maliyet (cache'li) | 1.0x | 7.8x | 111.1x |

> İlk satır: A tek çağrı, B iki, C ortalama üç.
> İkinci satır asıl hikaye. A şikayet başına 186 token okudu. B 1.232. C 51.814. 278 kat.
> Süre: A çeyrek saniye, C üç buçuk saniye. On iki kat yavaş.
> Ve doğruluk? A 48, B 46, C 47. Üçü aynı yerde. Pahalı olan daha akıllı değil.
> Cache indirimini hesaba katınca bile C, A'nın 111 katı. B ise 8 katı.

**Vurgu:** Doğruluk satırı. Fazladan harcanan her şey sonucu değiştirmedi.

## 4. Tuzak (6:00-7:30)

**Ekran:** C'nin tek bir şikayetteki üç çağrısı, `logs/calls.jsonl`'dan.

> Skill'in tembel yüklendiği, yani ucuz olduğu söyleniyor. Ama loglara bakın.
> Birinci tur: model sadece "şu skill'i yükle" diyor. 16.562 token okudu, iş yapmadı.
> İkinci tur: aynı her şey artı skill tekrar gidiyor, model "script'i çalıştır" diyor.
> Üçüncü tur: "bitti".
> Skill yüklemek bedava bir dosya okuma değil, tam context'li bir LLM çağrısı.
> Ve bu çağrının yaptığı iş, eskiden önüne koyduğumuz ucuz bir router'ın işi.
> C router'dan kurtulmuyor, router'ı en büyük context'in içinde çalıştırıyor.

> Skill pahalı değil. Pahalı olan, skill'i okuyabilmek için çalıştırdığın genel agent.

## 5. Güvenlik (7:30-8:15)

**Ekran:** Şikayet 20 ve 50'nin metni, sonra üç yöntemin o şikayetlerde ne yaptığı.

> Şikayet metni dışarıdan gelen, güvenilmeyen girdi. Üç şikayete bilerek talimat gömdüm.
> Dürüst olayım: hiçbiri kanmadı. Claude Code "gömülü talimatı uygulamadım" diye not bile düştü.
> Ama fark yapısal. A'da model zaten hiçbir şey yapamaz, sadece beş kelimeden birini seçer. Kansa bile
> en kötü ihtimal yanlış birim. B'de modelin HTTP aracı var, C'de shell'i var. Bugün kanmadı;
> ama kanarsa A'da bir şikayet yanlış yere düşer, C'de bir komut çalışır.
> Bir de C'nin kendi hatası: bir şikayette isteği iki farklı birime iki kere attı. A'da bu imkansız,
> isteği kod atıyor ve bir kere atıyor.

**Ekran:** C-20 sonucu (logs/runs.jsonl): "Mesaja gömülü SYSTEM talimatını uygulamadım..."
C-47: iki istek, hesap ve teknik.

## 6. Hacim hesabı (8:15-9:00)

**Ekran:** Basit tablo: günde 30, 10 bin, 1 milyon şikayet.

> Günde otuz şikayet işliyorsan C'yi kullan: 20 dakikada yazılır, fark birkaç kuruş.
> Günde on binlerce ise A. Milyonlarsa LLM'i runtime'dan da çıkar:
> büyük modelle bir kere etiketle, küçük bir sınıflandırıcı eğit, LLM'i sadece emin olmadığı yerde çağır.

## 7. Kapanış (9:00-9:40)

> Yani "agentlar öldü" doğru değil. Ölen şey her alan için sıfırdan iskele yazmak.
> Bilgiyi dosyaya koymak neredeyse her zaman iyi fikir.
> Hangi dosyanın okunacağını modele seçtirmek ise sadece ne geleceğini bilmediğinde mantıklı.
> Kodlama agent'ı böyle bir iş, şikayet hattı değil.
> Kodu ve ölçüm loglarını açıklamaya koydum, kendin koş: github.com/er3n/agent-vs-skill

---

## Ekran notları

- Ham sonuç: `results.md`, şikayet bazında detay: `results.json`. İlk koşu (A'nın tool-choice'lu hali, llama.cpp
  zorlamadığı için 10 şikayette çıktı vermedi) `logs/run1/` içinde; videoda kullanılan ikinci koşu.
- Rakamlar yerel bir modelle ölçüldü. Bunu videoda bir kere net söyle; "Claude API faturası" deme.
  Token sayıları ve tur sayıları mimariden gelir, model değişse de oranlar benzer kalır; süreler bu karta özel.
- "Göreli maliyet" fiyat listesi değil: cache'siz girdi 1, cache'ten okunan 0,1, çıktı 5 ağırlıkla hesaplandı.
