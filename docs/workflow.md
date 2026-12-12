# Object Studio’da Codex ile geliştirme

Yeni oturumu repo kökünde açın. Güncel durum için [handoff.md](handoff.md), tasarım sınırları için [architecture.md](architecture.md) ve değişen akışın kabul ölçütleri için [specs/ACCEPTANCE.md](../specs/ACCEPTANCE.md) dosyasını kullanın. `rg` ile ilgili sembolleri bulun ve dar satır aralıklarını okuyun. Uzun test çıktısını yerel günlükte tutup sonuç ve hata bölümünü inceleyin. Bir kabul akışı tamamlanınca sonucu devir belgesindeki ilgili satıra işleyin.

| İhtiyaç | Yöntem |
|---|---|
| Mimariyi yeniden değerlendirmek veya katmanlar arası kök neden bulmak | `$deep-audit` |
| Riskli bir değişikliği ya da teslimi kanıtlamak | `$verification` |
| Qt’de bir etkileşimi, dili veya yerleşimi gözden geçirmek | `$ui-ux-review` |

Beceriler `.agents/skills/` altında keşfedilir. Codex CLI 0.144.1, `skills/list` ile üç beceriyi hem kökten hem `object_studio/` altından repo kapsamında buldu. `codex debug prompt-input` iki konumda da `AGENTS.md` metnini ve beceri katalog girdilerini gösterdi. İlk bağlamda beceri gövdesi yer almadı. Açıkça çalıştırmak için yukarıdaki `$ad` biçimini kullanın. [Codex proje talimatları](https://learn.chatgpt.com/docs/agent-configuration/agents-md) · [Beceri keşfi](https://learn.chatgpt.com/docs/build-skills)

## Model ve ajan seçimi

Desteklenen modellerde düşük düzeyi küçük belge ve yerel düzeltmeler, ortayı olağan özellik ve regresyon incelemesi, yüksek düzeyi katmanlar arası arıza ve biçim geçişi için seçin. Ekstra yüksek düzeyi zor ve belirsiz mimari sorunlara ayırın. Mevcut global varsayılan `xhigh`; yapılandırma değiştirilmedi. Uygun düzeyi oturum seçicisinden veya tek çalıştırma için `codex -c model_reasoning_effort=medium` ile seçebilirsiniz. Bağımsız inceleme veya paralel doğrulama belirgin fayda sağlıyorsa ve yetki varsa alt ajan kullanın. Aynı dosya envanterini birden çok ajana vermeyin.

## Kurulum kararı

| Araç | Bu projedeki değerlendirme |
|---|---|
| RTK | Yaygın komutların çıktısını filtreleyen CLI ve Codex hook’u. Büyük komut çıktısı sürekli bir darboğaza dönüşürse yalnız ilgili komutlar için ölçülebilir. Şimdilik hedefli `rg`, sınırlı çıktı ve yerel günlük yeterli. [RTK](https://github.com/rtk-ai/rtk) |
| Serena | Sembol bulma ve güvenli yeniden adlandırma için LSP tabanlı MCP. Geniş çaplı Python/Java yeniden düzenlemelerinde sembol arama maliyeti ölçülürse değerlendirilebilir. [Serena](https://github.com/oraios/serena) |
| Context Mode | Büyük çıktıları yerel olarak depolayıp aranabilir hâle getirir. Mevcut akışın günlük ve ekran görüntüsü dosyaları aynı ihtiyacı basitçe karşılıyor. Bir başka çıktı sıkıştırıcıyla birlikte kullanmaya gerek yok. [Context Mode](https://github.com/mksglu/context-mode) |
| Caveman | Kısa yanıt için beceri ve ayrıca yerel proxy sunuyor. Kısa rapor biçimi proje içinde yeterli. Proxy, proje verisi veya kimlik doğrulama trafiği için ek bir katman oluşturur. [Caveman](https://github.com/JuliusBrussee/caveman) |
| ccusage | Yerel kullanım kayıtlarını özetler. Tek seferlik ölçüm yerel `token_count` olaylarından yapıldı. Düzenli, karma oturum raporları gerekirse değerlendirilebilir. [ccusage](https://github.com/ccusage/ccusage) |

Üçüncü taraf araç kurulmadı ve MCP yapılandırması değiştirilmedi. Codex’in proje talimatları, isteğe bağlı becerileri ve yerel tanılama komutları yeterli. İleride kurulum veya global değişiklik için önce kullanıcı onayı alın.

## Ölçüm

12 Aralık 2026’da `AGENTS.md` 4.078 bayttan 2.095 bayta indi. Aynı komut, aynı kısa istem ve aynı repo kökü ile oluşturulan `codex debug prompt-input` çıktısı, yeni beceri katalog girdileri dahil, 19.143 karakterden 18.114 karaktere indi (%5,4). Bu, yerel serileştirilmiş istemin boyutudur.

Değişiklik öncesinde mevcut proje oturumundan okunan son `token_count` örneği 219.213 girdi tokenı içeriyordu. 218.880’i önbellekten, 333’ü önbellek dışından geldi. 35 çıktı tokenının 8’i muhakemeydi. Bildirilen bağlam penceresi 475.000 token, o örnekte girdi bunun yaklaşık %46’sıydı. Ölçüm yalnız kullanım alanlarını okudu. Eşdeğer canlı görevlerle kontrollü öncesi/sonrası A/B çalıştırılmadı. Karakter ve terminal çıktısı ölçümleri abonelik kotasındaki tasarrufu göstermez.
