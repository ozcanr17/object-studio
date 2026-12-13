# İki Inspector’ı aynı laboratuvarda karşılaştırma

Amaç, mevcut aracın Object Studio’ya hangi yeni bilgileri katabileceğini ölçmek. Bu çalışma yalnızca izinli sentetik envanter laboratuvarı içindir. Diğer Inspector’ın erişim yöntemi, dışa aktarım biçimi ve sunduğu eylemler henüz bilinmiyor. Bu belge bir hazırlık kılavuzudur. Uygulamalar arasında çalışan bir bağlantı kurulmadı.

Çevrimdışı ilk çalıştırma için [devir notundaki komutları, başarı ölçütünü ve çıktı listesini](handoff.md#ikinci-bir-inceleyiciyle-karşılaştırma) izleyin.

## Önce öğrenilecekler

Aşağıdaki bilgileri aracın yardım sayfasından veya yetkili geliştiricisinden alın. Gerçek sistem ekranı, hesap bilgisi, bellek dökümü veya üretim verisi gerekmez. Bilgileri çevrimdışı ortamda tutun.

| Soru | Neyi belirler? |
| --- | --- |
| Araç adı, sürümü, işletim sistemi ve desteklenen Java/OpenJFX sürümleri nedir? | Aynı sürümlerde tekrarlanabilir bir karşılaştırma yapılabilir mi? |
| Önceden açılmış laboratuvarı okuyabiliyor mu? Özel başlatma gereksinimi belgelenmiş mi? | Başlangıç bağımlılığı ve uygulama tarafında gereken izinler |
| Nesne ağacını mı, erişilebilirliği mi, görünür metni mi, ekran görüntüsünü mü kullanıyor? | Hangi verinin gerçek nesne özelliği, hangisinin tahmin olduğu |
| İzinli JSON, CSV, XML çıktısı veya belgelenmiş salt okunur API var mı? Alan sözlüğü bulunuyor mu? | Dosya üzerinden karşılaştırma veya olası sağlayıcı seçimi |
| Seçici ve kimlik iki yeniden başlatmada korunuyor mu? Tekil olmayan eşleşmeleri nasıl gösteriyor? | Katalogda güvenilebilecek aday alanlar |
| Güncellemeler sorguyla mı, olayla mı geliyor? Eylem sonucu nasıl doğrulanıyor? | Eski veri ve yanlış başarı riski |
| Yeniden kullanım ve entegrasyon yetkisi var mı? | İzin verilen paylaşım ve geliştirme kapsamı |

## Ölçüm sırası

1. [Doldurulabilir karşılaştırma tablosunu](inspector_comparison.csv) her Java sürümü için ayrı kopyalayın. Ortam, sürüm, oturum ve başlangıç biçimini kaydedin. Süreleri aynı VM ve ekran ölçeğinde karşılaştırın.
2. Önce standart sentetik `FxPlayground` penceresini inceleyin. Sonra [Preloader oturumunu](offline_setup.md#inspector-ile-javafx-preloader) ayrı kaydedin. Birinde yalnız pencere, diğerinde 44 kayıt görmek iki yöntemi eşdeğer yapmaz. Yalnız aynı görünür kapsamı ve açık sekmeyi karşılaştırın.
3. Aynı anlık durumda iki araçla salt okunur ölçüm yapın. Araçlar farklı başlatma biçimi gerektiriyorsa laboratuvarı başlangıç değerleriyle ayrı ayrı açın. Yalnız sentetik veri kullanın. Diğer araç desteği doğrulanmadıysa ilgili hücreyi **denenmedi** olarak bırakın.
4. Başlığı aynı iki Mode alanını, liste ve açılır listeyi, kapalı sekmeyi ve salt okunur alanı özellikle karşılaştırın. Bulunan sayılarla birlikte kaçırılan ve fazladan üretilen nesneleri yazın. Açılır listenin iç görünümünü ikinci bir bağımsız liste saymayın.
5. Bir seferde yalnız bir araç işlem yapsın. Sonucu farklı bir alandan veya hedefteki görünür değişimden kontrol edin. Örneğin bir seçimin ardından salt okunur seçim metnini okuyun. Süre ölçerken ilk keşfi ve sonraki okumayı ayırın. Aynı işlemi beş kez tekrarlayıp ortanca süreyi kaydedin.
6. Uygulamayı yeniden açın, aynı etiket ve farklı sekme yoluyla eşleşmenin korunduğunu kontrol edin. Sonuçları ve açık sorunları [devir notuna](handoff.md) özetleyin.

## Boş etiket için kullanıcıyla karar verme

Diğer inceleyicide bir alan adı görmek o adın kaynağını göstermez. Yalnızca proje laboratuvarında her fark için aşağıdaki sorulardan eksik olanı sorun. Yanıt yoksa sonucu belirsiz bırakın.

| Gözlem | Sorulacak soru | Sonraki test |
| --- | --- | --- |
| İkinci araç bir ad gösteriyor | Bu metin hangi ham alandan geliyor, araç kendisi mi türetiyor? | Ham `label`, `properties.caption`, `properties.caption_method`, `alias` ve `locator` değerlerini ayrı karşılaştırın. |
| Solda aynı hizada bir yazı var | Aynı grupta başka bir alan da bu yazıya aday mı? | İkinci aday ekleyin. Tekil bağ kanıtı kalmıyorsa otomatik eşleşmeyi reddedin. |
| Aynı ad iki kez görünüyor | Hangi üst sekme, iç sekme ve grup açık? | `Profiles` ve `Defaults` altındaki `Mode` alanlarını ayrı gözlemleyin. |
| Bir araçta 20 alan, diğerinde 5 alan var | Aynı nesne ve anda tam alanlar mı dışa aktarıldı? | Ham sağlayıcı kaydı, katalog ve seçili dışa aktarım alanlarını ayrı sayın. |

CSV kopyasında örnek sonuçları temizleyin. Değerleri tutarlı sentetik simgelerle değiştirin. Aynı etikete iki yerde aynı simgeyi verin. Eksik alan, boş metin, `false` ve sıfır ayrımını koruyun. Makine adı, kullanıcı adı, PID, gerçek dosya yolu ve ekran görüntüsü eklemeyin. Örnek bir satır aşağıda verilmiştir.

```csv
11,X11,Sentetik,Boş ad,Tab_A > Group_B > Field_1,Tek aday,label boş,Caption_A,Kaynak bilinmiyor,,Bağ açıkça yayımlandı mı?
```

Yanıtı doğrudan eşleştirme kuralına dönüştürmeyin. Önce [küçük bir regresyon testi](../.agents/skills/fixture-review/SKILL.md) oluşturun. Tekil ve çelişkili örnekleri ayrı sınayın. Kural ancak gözlemle doğrulanıp geliştirici tarafından incelendikten sonra değişsin.

## Verileri karşılaştırma ve olası birleştirme

İlk tercih çevrimdışı, salt okunur ve belgelenmiş bir veri çıktısıdır. Betikleri içe aktarıp çalıştırmayın. Mevcut araç yalnız ekranda gösterim sunuyorsa önce CSV’yi elle doldurun. Otomatik eşleme için gerçek biçimi temsil eden birkaç sentetik örnek ve alan sözlüğü yeterlidir.

| Karşılaştırılan özellik | Object Studio’da karşılığı | Karar |
| --- | --- | --- |
| Pencere, iç sekmeler, grup | `window`, `tab`, `panel` | Tam yolu ve sırayı koruyun. |
| Tür, teknik sınıf, görünen ad | `role`, `properties.class`, `label` | Ham değer, standart rol ve kullanıcı takma adı ayrı kalsın. |
| Teknik tanım ve alternatif kimlikler | `locator`, `identity_candidates` | Sağlayıcıya özgü kimliği kaynak adıyla saklayın. Oturumlar arasında kararlılığını sınayın. |
| Değer, seçim, düzenlenebilirlik, görünürlük | `properties` | Değerin yanında durum, kaynak ve gözlem zamanını koruyun. `false`, 0, boş metin ve okunamayan alan farklıdır. |
| Liste, tablo ve ağaç | `options`, `selection`, `headers`, `cells`, `expanded` | Tamlık, görünür sütun ve dal yolunu birlikte karşılaştırın. |
| Koordinat, PID, pencere tanıtıcısı | `observation` ve pencere özellikleri | Yalnız anlık ölçümdür. Kalıcı anahtar olarak kullanmayın. |
| İşlem desteği | `capture.available_actions` | Bir kaynağın okuduğu veriden başka bir kaynağın yazma yetkisi çıkarılamaz. |

Aynı isimli iki nesne varsa ilk eşleşmeyi kabul etmeyin. Pencere, sekme yolu, grup, tür ve doğrulanmış teknik bilgi ile tekilleştirin. İki araç çelişirse her iki gözlemi kaynağı ve zamanı ile ayrı tutun. Çelişkiyi çözmeden eylem başlatmayın. Güncel [nesne sözleşmesini](objects_format.md) koruyun.

**İlk teslim ölçütü** iki bağımsız sentetik çıktının aynı ve farklı alanlarını okunabilir biçimde raporlamaktır. Sonraki adım için diğer aracın belgelenmiş dışa aktarım veya API sözleşmesi ve kullanım izni gerekir. Doğrulanmamış süreçlere erişim, hesaplar arası erişim veya çalışan JVM’e bağlanma bu kapsamın dışındadır.
