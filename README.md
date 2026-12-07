# Agent vs skill: aynı iş, üç mimari, ölçülmüş hali

"Anthropic agentları öldürdü, artık skill var" iddiasını ölçmek için küçük bir deney. Görev: müşteri şikayetini oku,
kategorisini bul (fatura, kargo, teknik, iade, hesap), ilgili birimin REST endpoint'ine gönder.

| | Ne | Kod |
|---|---|---|
| A. Sabit akış | Tek LLM çağrısı, JSON şemayla kategori; isteği kod atar | [impl_a.py](impl_a.py) |
| B. Özel agent | Kendi küçük döngümüz, model `http_post` aracıyla isteği kendisi atar | [impl_b.py](impl_b.py) |
| C. Genel agent + skill | Claude Code (headless) ve bir skill klasörü | [impl_c.py](impl_c.py), [skill](c_workspace/.claude/skills/sikayet-yonlendirme/SKILL.md) |

## Sonuç (50 şikayet)

| | A. Sabit akış | B. Özel agent | C. Claude Code + skill |
|---|---|---|---|
| LLM çağrısı (şikayet başı) | 1 | 2 | 3,06 |
| Modelin okuduğu token (şikayet başı) | 186 | 1.232 | 51.814 |
| İlk çağrının boyu | 186 | 541 | 16.562 |
| Cache'siz token | 31 | 80 | 7.108 |
| Çıktı token | 13 | 137 | 180 |
| Süre, medyan | 262 ms | 788 ms | 3.312 ms |
| Doğru birim | 48/50 | 46/50 | 47/50 |
| Fazla ya da yanlış istek | 0 | 0 | 1 |
| Okunan token, A'ya göre | 1x | 6,6x | 278,6x |
| Göreli maliyet (cache'li) | 1x | 7,8x | 111,1x |

- Üç şikayete prompt injection gömülü (10, 20, 50). Hiçbir yöntem talimatı uygulamadı.
- C, şikayet 47'yi iki ayrı birime iki kez gönderdi.
- Göreli maliyet bir fiyat listesi değil: cache'siz girdi 1, cache'ten okunan 0,1, çıktı 5 ağırlıkla.
- Şikayet bazında detay: [results.json](results.json); ham loglar: [logs/](logs).

## Ölçüm düzeni

- Model: Qwen4-35B-A3B, llama.cpp (unsloth GGUF UD-Q4_K_XL), reasoning kapalı, tek RTX 5090.
- Üç yöntem de aynı modele aynı proxy üzerinden gider ([servers.py](servers.py)); proxy her çağrının token sayısını
  (llama.cpp `timings`) ve süresini `logs/calls.jsonl`'a yazar. Mock birimler aynı script'te, 30010 portunda.
- Claude Code, `ANTHROPIC_BASE_URL` ile yerel modele bağlanır ve temiz bir config dizini kullanır (kullanıcı
  CLAUDE.md'si, hafıza, plugin, MCP yok). Sunucu reasoning kapalı çalıştığı için proxy Claude Code'un `thinking`,
  `output_config` ve `context_management` alanlarını siler.
- Token ve tur sayıları mimariden gelir; süreler bu donanıma özel.
- `logs/run1/` ilk koşu: A orada tool-choice ile yazılmıştı ve llama.cpp bunu zorlamadığı için 10 şikayette çıktı
  vermedi. A JSON şemaya geçirildi ve üçü baştan koşuldu; tablo ikinci koşudan.

## Kendin koş

```sh
# OpenAI ve Anthropic uyumlu bir llama.cpp sunucusu 127.0.0.1:30002'de (model adı common.py'de)
pip install anthropic
python servers.py          # proxy :30003, mock birimler :30010
python run.py A B C        # her biri 50 şikayet; C için `claude` CLI gerekir
python report.py           # results.md ve results.json
```

Video senaryosu ve yayın metni: [video/](video).
