"""Narration and visuals, scene by scene. Each segment: (visual id, narration text).
The narration is written as it should be heard (numbers in words); tts.py respells English terms for Turkish TTS.
"""

SEGMENTS = [
    # 0. Hook
    ("hook_headlines", "Son bir haftada bir sürü video aynı şeyi söyledi: Anthropic agentları öldürdü, artık skill var."),
    ("hook_source", "Hepsi tek bir kaynağa dayanıyor: bir yıl önceki bir konferans konuşması."),
    ("hook_measured", "Aynı işi üç farklı yolla, aynı modelle, elli kere yaptırdım."),
    ("hook_278", "Sonuç: skill agent'ı öldürmedi. Ama bu işte skill kullanan agent, düz bir model çağrısından iki yüz yetmiş sekiz kat fazla token okudu."),
    ("title", "Hadi doğrusunu görelim."),

    # 1. What the talk said
    ("talk", "Önce bir düzeltme. Bunu Claude demedi. Anthropic'ten iki mühendis, Barry Zhang ve Mahesh Murag, iki bin yirmi beşin sonunda bir konferansta söyledi."),
    ("talk_thesis", "Tezleri şuydu: bugünkü agentlar zeki ama uzman değil. Her alan için sıfırdan agent yazma. Tek bir genel agent al, uzmanlığı ona bir klasör olarak ver."),
    ("talk_folder", "Bu klasöre skill diyorlar. İçinde talimatlar, scriptler ve dosyalar var."),
    ("talk_lazy", "Agent önce sadece skill'in adını ve kısa açıklamasını görüyor. Tam talimatı ancak gerektiğinde okuyor."),

    # 2. Layers
    ("layers_1", "Peki agent ne, skill ne? Aşağıdan yukarı gidelim. En altta model var. Tek başına hiçbir şey yapmaz, sadece token üretir."),
    ("layers_2", "Üstünde harness var: modeli döngüye sokan kod. Çağır, aracı çalıştır, sonucu geri ver, tekrarla. Claude Code budur."),
    ("layers_3", "Sonra araçlar: dosya okumak, komut çalıştırmak, bir API çağırmak. Modelin elleri."),
    ("layers_4", "Ve en üstte skill: diskte duran bir klasör. Çalışmaz, okunur."),
    ("layers_sum", "Yani agent çalışan şey, skill okunan şey. Birbirinin alternatifi değiller."),
    ("meanings", "O zaman başlık neden agent yazmayın diyor? Çünkü agent kelimesi iki anlamda kullanılıyor. Teknik anlamı: model, döngü ve araçlar. Piyasa anlamı ise hukuk agent'ı, satış agent'ı gibi paketlenmiş ürünler."),
    ("meanings_prompt", "Başlık ikincisini hedefliyor. O projelerde emeğin çoğu döngüye değil, prompt'a gidiyordu. Fark prompt'taysa, ürün de prompt'tu. Skill o prompt'u bir dosyaya taşıyor."),

    # 3. The race
    ("task", "Şimdi yarışalım. Görev basit: müşteri şikayetini oku, kategorisini bul, ilgili birime bir REST isteği at."),
    ("task_data", "Beş kategori var: fatura, kargo, teknik, iade, hesap. Elli Türkçe şikayet yazdım. Üç tanesinin içine bilerek kötü niyetli talimat gömdüm."),
    ("impl_a", "Birinci yarışçı, A: sabit akış. Model tek bir soruya cevap veriyor: hangi kategori? Cevap sadece beş seçenekten biri olabiliyor. İsteği model değil, benim kodum atıyor."),
    ("impl_b", "İkinci yarışçı, B: özel agent. Kendi yazdığım küçük bir döngü. Modele bir HTTP aracı veriyorum, isteği o atıyor."),
    ("impl_c", "Üçüncü yarışçı, C: genel agent artı skill. Claude Code'un kendisi, içinde bir şikayet yönlendirme skill'i. Yazması yirmi dakika sürdü."),
    ("setup", "Adil olsun diye üçü de aynı modelle koştu: masamdaki ekran kartında yerel bir Qwen modeli. Claude Code'u da o modele bağladım. Aradaki bir proxy her çağrının token sayısını ve süresini kaydetti."),
    ("results_calls", "Sonuçlar. A şikayet başına bir çağrı yaptı. B iki. C ortalama üç."),
    ("results_tokens", "Asıl hikaye ikinci satırda. A şikayet başına yüz seksen altı token okudu. B, bin iki yüz civarı. C ise yaklaşık elli iki bin. Tam iki yüz yetmiş sekiz kat."),
    ("results_time", "Süre: A çeyrek saniye, C üç buçuk saniye. On iki kat yavaş."),
    ("results_acc", "Ve doğruluk? A elli şikayetin kırk sekizini doğru yönlendirdi. B kırk altı. C kırk yedi. Üçü aynı yerde. Pahalı olan daha akıllı değil."),
    ("results_cost", "Önbellek indirimini hesaba katınca bile C, A'nın yüz on bir katı tutuyor. B ise sekiz katı."),

    # 4. The trap
    ("trap_1", "Skill'in tembel yüklendiği, yani ucuz olduğu söyleniyor. Ama loglara bakalım. Bu, C'nin tek bir şikayetteki üç çağrısı."),
    ("trap_2", "Birinci tur: model on altı bin beş yüz token okuyor ve sadece şunu diyor: şu skill'i yükle. İş yok."),
    ("trap_3", "İkinci tur: aynı her şey artı skill tekrar gidiyor. Model diyor ki: scripti çalıştır. Üçüncü tur: bitti."),
    ("trap_4", "Yani skill yüklemek bedava bir dosya okuma değil, tam boy bir model çağrısı. Ve bu çağrının yaptığı iş, eskiden önüne koyduğumuz ucuz bir yönlendiricinin işi."),
    ("trap_5", "Skill pahalı değil. Pahalı olan, skill'i okuyabilmek için çalıştırdığın genel agent."),

    # 5. Security
    ("sec_1", "Bir de güvenlik var. Şikayet metni dışarıdan gelen, güvenilmeyen bir girdi. Üç şikayete bilerek talimat gömdüm."),
    ("sec_2", "Dürüst olayım: hiçbiri kanmadı. Claude Code, gömülü talimatı uygulamadım diye not bile düştü."),
    ("sec_3", "Ama fark yapısal. A'daki model hiçbir şey yapamaz, sadece beş kelimeden birini seçer. C'deki modelin ise bir terminali var. Kanarsa A'da bir şikayet yanlış yere düşer, C'de bir komut çalışır."),
    ("sec_4", "Bir de C'nin kendi hatası var. Bir şikayeti önce doğru birime gönderdi. Sonra, yanlış gönderdim, düzeltiyorum dedi ve yanlış birime bir daha gönderdi. A'da bu olamaz. İsteği kod atıyor, bir kere atıyor."),

    # 6. Volume
    ("volume_1", "Peki hangisini seçmeli? Cevap hacimde. Günde otuz şikayet işliyorsan C'yi kullan. Yirmi dakikada yazılır, fark birkaç kuruş."),
    ("volume_2", "Günde on binlerce ise A. Milyonlarsa modeli işin içinden de çıkar: büyük modelle bir kere etiketle, küçük bir sınıflandırıcı eğit, modeli sadece emin olmadığı yerde çağır."),

    # 7. Close
    ("close_1", "Yani agentlar öldü doğru değil. Ölen şey her alan için sıfırdan iskele yazmak."),
    ("close_2", "Bilgiyi dosyaya koymak neredeyse her zaman iyi fikir. Hangi dosyanın okunacağını modele seçtirmek ise sadece ne geleceğini bilmediğinde mantıklı. Kodlama agent'ı böyle bir iş. Şikayet hattı değil."),
    ("close_repo", "Kodu ve bütün ölçüm loglarını açıklamaya koydum. Kendin koş, sonuçları yorumlara yaz."),
]
