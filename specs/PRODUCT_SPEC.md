# Ürün gereksinimleri — Object Studio

Windows + Linux için `PLATFORMS.md` ekini uygula. Ortak PyQt5 UI ve ayrı platform fixture doğrulamaları bu sürümde zorunlu hedeflerdir.

## 1. Amaç
Bağımsız, offline, derlemesiz Python GUI aracı. Genel amaçlı sentetik masaüstü test uygulamalarında erişilebilir nesneleri keşfetme, inceleme, kataloglama ve okunabilir örnek test tanımları üretme. Bir IDE veya kapsamlı test orchestrator değildir. Bu plan özel sistem entegrasyonu içermez.

## 2. Arayüz / UI-UX
- Sakin, profesyonel masaüstü görünümü, koyu tema, okunabilir font, dengeli boşluk ve yüksek kontrast. Temel işlemler 1280×720’de erişilebilir, arayüz DPI ölçeklemeyi destekler.
- Türkçe ve İngilizce ana görünümün solunda pencere, sekme ve bileşen ağacı, sağında seçili bileşenin Inspector verileri bulunur. Sol panelde tek tür filtresi ve sol altta Ağaç/Tablo düğmesi vardır. Tablo ilk açılışta alanın %60’ını, ayrıntılar %40’ını alır. Ayırıcı konumu görünüm bazında saklanır. Tablo etiket, tür, pencere, sekme, grup, Python adı ve durumu ayrı sütunlarda gösterir. Arama ve çoklu seçim desteklenir. Katalog açma, çalışan bir örnek gerektirmez.
- Üst bölüm **Hedef pencere**, **Canlı Tarama** ve **Tıklayarak Seç** denetimlerini bu sırayla gösterir. Ayrı başlatıcıların açtığı kayıtlı sentetik örnekler hedef listesinde görünür. Canlı Tarama seçili örneğin açık pencerelerini izler. Seçilen nesne ağaçta veya tabloda vurgulanır. Liste boşken başlatma yolu açıklanır.
- Python adı Ayrıntılar panelindeki kopyalama, kaydetme ve vazgeçme simgeleriyle düzenlenir. Simgeler daima görünür. Kaydedilmemiş ad turuncu, doğrulama hatası kısa süre kırmızıdır ve araç ipucuyla açıklanır. Tablodaki ad hücresine çift tıklamak aynı düzenleyiciyi açar. Ayrıntılar panelinde etiket, rol, sınıf, değer, etkinlik, görünürlük, seçim, renk bilgisi, liste seçenekleri ve teknik seçici bulunur. Özelliklerin kaynağı ve sınırları gösterilir.
- Kod, katalog, dosya değişiklikleri ve proje önizlemesi Dışa Aktar sayfasındadır. Yakalama günlüğü ve uyarılar İşlem Geçmişi sayfasındadır. Alt satırlar aktif erişilebilirlik kaynağını, kayıt ve seçim sayılarını, katalog uyarılarını ve tarama durumunu bildirir.
- Türkçe ve İngilizce araç ipuçları, F1 ile açılabilen adım adım çevrimdışı Yardım sayfası, tarama ilerlemesi ve iptal bulunur. Ctrl+1 Tıklayarak Seç’i, Ctrl+2 Canlı Tarama’yı denetler. Tablo sütunları ve görünüm tercihleri yerel saklanabilir.
- Inspector kayıtlı Qt ve JavaFX örneklerinde gözlemlenen nesne için geçerli işlemleri gösterir. Metin değiştirme, tıklama ve seçenek seçme sonrasında gözlem yenilenir. Ayrıntı sekmeleri nesnenin verisine göre açılır. Pencere ve sekme katalog adları otomatik Python adlarını günceller. **Kontrol** düzenleyicisi gözlenen alanın türüne uyar ve sekmelerin durumu hedef değiştirilmeden yoklanır.
- Alt durum çubuğu canlı taramada gözlemlenen tekil bileşen sayısını ve işlem sürerken küçük bir ilerleme göstergesini gösterir. Temalı uygulama başlığında küçültme, büyütme/geri yükleme ve kapatma bulunur.
- Ayarlar desteklenen yazı tipini, ağırlığı ve boyutu saklar. Bileşen ağacı tür sütununu içeriği kadar genişletir. Sağ üstte yalnızca seçili bileşen için kullanılabilir işlemler ikon ve metinle görünür. **Oku** komutunun sonucu sağ panelde gösterilir.
- Qt ve Swing örneklerinde canlı okuma, metin silme, açık onay kutusu durumları, tarih ve sayı alanları ile sekme açma desteklenir. Kaynak etiketi ve teknik seçici ayrı kalır. Etiket ilişkisi sağlayıcı bağına veya aynı kapsayıcıdaki tekil bitişik çifte dayanır. Göster, açık örnek pencerede doğrulanan tekil ve görünür bileşeni ayarlanabilir süreyle sarı çerçeveyle vurgular.
- Seçenekler sekmesinde okunan değerler aranabilir. İşlem uygulamak için açılan seçim listesi en çok on satır gösterir. Kalan seçeneklere tekerlek, dikey kaydırma çubuğu veya klavyeyle ulaşılır.
- Seçim, pencere veya tüm katalog `<proje>_objects.sikuli/<proje>_objects.py` içinde veri olarak yazılır. Her bileşen sol kenardan başlayan ayrı bir Python atamasıdır. Alanlar ve uzun listeler okunabilir, girintili satırlara ayrılır. `OBJECTS` bu atamaları listeler. Varsayılan Temel alanlar profili kimlik adaylarını, seçiciyi, gözlenen anlık adresi, görsel sıralamayı ve kontrol durumunu saklar. Tam seçenek listeleri, hücreler ve ayrıntılı sağlayıcı değerleri Tüm alanlar veya Alanları seç ile alınabilir. Dışa aktarma önizleme, diff ve onay üzerinden ilerler. Önizlemede bileşene atlanabilir. Kayıt sonrası tam dosya yolu ve klasör açma denetimi gösterilir.
- İşlem Geçmişi altında geçerli katalog veya kayıtlı bir dosya referans alınabilir. Tekil seçiciler için önceki ve sonraki değerler gösterilir. Referans karşılaştırması JSON kanıtı üretir. Qt geometri örneğinde kaynağı belli renk örnekleri bağımsız bir çizim ölçümüdür.

## 3. Capture akışları (yalnızca sentetik fixture)
- Pick Element, açık fixture’da tıklanan bileşeni ilk seferde kataloğa ekler. Aynı teknik seçiciyle daha önce eklenen kayıt seçilir. Kapsam dışı pencereye geçilirse yakalama durur.
- Live Capture: kullanıcı fixture sekmelerini ve menülerini gezinirken erişilebilirlik değişikliklerini doğrudan kataloğa ekle. Durdurulduğunda bulunan kayıtlar listede kalır ve günlüğe yazılır. Yinelenen kayıtları ayıkla. Hidden, visible, not-yet-discovered ve unavailable ayrı.
- Compare/Merge: yeni snapshot ile katalog arasındaki farkı göster; alias ve elle düzenlenen açıklamaları koru.

## 4. Bileşen modeli ve fixture doğrulaması
| Tür | Gösterilecek bilgiler ve laboratuvar davranışı |
|---|---|
| ComboBox / ComboBoxList | Tam çok kelimeli seçenekler, mevcut seçim, fixture'ın desteklediği seçimler. Kaydırılabilir açılır liste, erişim kanıtı varsa ayrı tür olarak gösterilir. |
| Textbox/TextArea | Mevcut metin, boş durum, düzenlenebilirlik, fixture içindeki yazma/silme davranışının doğrulanması |
| Button/Radio/Checkbox/Toggle | enabled, visible, selected (uygunsa), fixture test olayı |
| Kaydırılabilir liste | Görünen ve desteklenen tüm seçenekler, seçili değer, uzun/çok kelimeli seçenekler |
| Label / read-only | Görünen değer, salt okunur durumu |
| Liste / tablo | Satırlar, sütunlar, hücreler (backend destekliyorsa), arama/filtre ve fixture veri doğrulaması |
| Pasif alanlar | enabled/disabled, visible/showing ve selected farklı özellikler olarak |
| Renk | Foreground/background/border birbirinden ayrı; model rengi ve görünen piksel rengi farklı olabilir. Erişilebilirlik renk sunmuyorsa unknown; sentetik fixture beklenen değerleri karşılaştırma için sunabilir. |
| Custom canvas | Standart bileşen ağacında bulunmayan şekiller için dürüst unsupported durumu. Yalnızca geometrik çizim örneği; özel harita yok. |

## 5. Label-based repository
Kullanıcıya görünen label'ı değiştirmeden sakla. Birden fazla aynı label varsa pencere/sekme/panel kapsamıyla ayır. Label yoksa kullanıcı onaylı alias; otomatik tahmin kesin bilgi olarak gösterilmez. Türkçe/Unicode label ve çok kelimeli isimler korunur; Python alias deterministik, ASCII ve snake_case olabilir. Çakışma durumunda açık uyarı ve düzenleme. Kalıcı katalogda kaynak türü, fixture kimliği, pencere, sekme, bölüm, label, role, alias, keşif durumu, desteklenen özellikler ve gözlem zamanı. Geçici ID ayrı.

Örnek sentetik isimler:
- `ayarlar_gorunum_tema_combobox`
- `ayarlar_gorunum_tema_combobox_item_koyu_mod`
- `ayarlar_gorunum_uygula_button`

## 6. Export / Generate
Tek bileşen, seçili bileşenler, seçili seçenekler, tüm liste seçenekleri, pencere kataloğu, tüm sentetik proje, panoya kopyalama ve önizleme. Üretilen alias'lar geçerli Python tanımlayıcısı olmalı. JSON katalog ve Python/Jython 2.7 uyumlu **deklaratif fixture tanımları / örnek fonksiyon şablonları** üret. Bağlantı veya gerçek uygulama manipülasyon kodunu otomatik oluşturma; fixture testleri kendi açık test arayüzünde çalışır.

Örnek çıktı yapısı:
```
proje_adi/
  components_lib.sikuli/
    components_lib.py
    components.json
  examples/
    fixture_example.py
```
Var olan dosyalar için diff göster, generated bölümleri sınırla, alias çakışmalarını engelle, yedek oluştur, kullanıcı onayıyla atomik kaydet. Tekrar export aynı girdiyle kararlı sonuç üretmeli. Jython 2.7 sözdizimi için f-string, type annotation vb. kullanma. Gerçek Jython runtime yoksa yalnızca sınırlı doğrulama yapıldığını belirt.

## 7. Önerilen dizin yapısı
```
ObjectStudio/
  AGENTS.md
  START_CODEX.md
  README.md
  main.py
  start.sh
  object_studio/
    ui/                 # Qt veya GTK ekranları, tema
    model/              # component, catalog, capability
    capture/            # fixture kapsamlı keşif ve snapshot
    export/             # preview, isimlendirme, şablonlar
    fixtures/           # fixture kayıtları / güvenli kapsam kontrolü
  playground/
    java/src/
    java/build.sh
    gtk/
  specs/
  tools/
  tests/unit/
  tests/integration/
  tests/gui/
  docs/
```
Bu dizin öneridir; basit bir MVP için gerektiğinde daha az dosya kullan. Gerçek davranışa göre mimariyi belgeleyerek değiştir.
