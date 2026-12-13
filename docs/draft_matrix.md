# CentOS 8 üzerinde SikuliX taslak sonuçları

13 Aralık 2026 · X11, root, SikuliX 2.0.5 / Jython, sentetik Qt ve JavaFX. Her satır genel taslakla canlı oturumda ayrı çalıştırıldı. İlk koşumda 64 kontrol geçti. JavaFX hücreleri ve menü öğesi çizimden önce okunuyordu. Koşucu artık dört öğenin ekran sınırlarının hazır olmasını bekliyor. İkinci koşumda 68 kontrol geçti.

19 Qt nesnesi AT-SPI üzerinden bulundu. Ek test sayfasındaki 15 ölçüm Qt modelinden geliyor. JavaFX’te 32 nesne modelden, 2 nesne sahne ağacından geldi. Kaynak sütunu nesneyi sağlayanı belirtir. Değişiklikler laboratuvar oturumu üzerinden yapılır. Bölge kontrolü yalnızca geçerli koordinatlarla pozitif genişlik ve yüksekliği doğrular. Tıklama, piksel doğruluğu veya bağımsız uygulamalarda destek anlamına gelmez.

| Taslak | Qt | JavaFX | Denenen işlem |
|---|---|---|---|
| `window` | PASS · AT-SPI | PASS · model | Bölge |
| `group` | PASS · AT-SPI | PASS · model | Bölge |
| `tab` | PASS · AT-SPI | PASS · model | Sekmeyi aç ve seçili olduğunu doğrula |
| `textbox` | PASS · AT-SPI | PASS · model | Yaz, oku, sil ve yeniden yaz |
| `label` | PASS · AT-SPI | PASS · sahne | Başlık metnini oku |
| `button` | PASS · AT-SPI | PASS · model | Etkinliği kontrol et, Apply’a tıkla ve Status değerini doğrula |
| `checkbox` | PASS · AT-SPI | PASS · model | İşareti kaldırıp tekrar koy |
| `radio_button` | PASS · AT-SPI | PASS · model | Tıkla ve seçimi doğrula |
| `switch_button` | PASS · AT-SPI | PASS · model | Tıkla ve açık durumunu doğrula |
| `combobox` | PASS · AT-SPI | PASS · model | Seç ve seçimi doğrula |
| `comboboxlist` | PASS · AT-SPI | PASS · model | Son seçeneği seç ve doğrula |
| `combobox_item` | PASS · AT-SPI | PASS · model | İlk seçeneğin tekilliğini, seçimini ve sonucunu doğrula |
| `list` | PASS · AT-SPI | PASS · model | Son öğeyi seç, doğrula ve kopyalanan değerle karşılaştır |
| `table` | PASS · AT-SPI | PASS · model | Aynı satırda ID 3 ve değer 15, farklı satırdan 20 reddedildi |
| `tree` | PASS · AT-SPI | PASS · model | Dalı aç, tam yoldan seç ve kapatmayı doğrula |
| `slider` | PASS · AT-SPI | PASS · model | 115 ata ve oku |
| `spinbox` | PASS · AT-SPI | PASS · model | 14 ata, artır ve azalt |
| `date` | PASS · AT-SPI | PASS · model | 2027-02-17 ata ve oku |
| `unit_button` | PASS · model | PASS · model | °F seç ve doğrula |
| `canvas` | PASS · AT-SPI | PASS · model | Bölge |
| `textarea` | PASS · model | PASS · model | İki satırlı metni oku |
| `cell` | PASS · model | PASS · model | Bölge |
| `menu` | PASS · model | PASS · model | Bölge |
| `menuitem` | PASS · model | PASS · model | Bölge |
| `listitem` | PASS · model | PASS · model | Bölge |
| `header` | PASS · model | PASS · model | Bölge |
| `image` | PASS · model | PASS · model | Bölge |
| `link` | PASS · model | PASS · model | Bölge |
| `hyperlink` | PASS · model | PASS · model | Bölge |
| `treeitem` | PASS · model | PASS · model | Bölge |
| `split_button` | PASS · model | PASS · model | Bölge |
| `custom` | PASS · model | PASS · model | Bölge |
| `document` | PASS · model | PASS · model | Bölge |
| `progressbar` | PASS · model | PASS · sahne | Bölge |

## Katalog değişkenleriyle doğrulama

Paketin 106 tekil nesne değişkenini ve bunlara karşılık gelen test fonksiyonlarını SikuliX/Jython yükledi. Katalog üzerinden 34 türün Qt ve JavaFX’teki 68 kontrolü geçti. İlk katalog koşumunda Qt menüsünün yerel erişilebilirlik ölçümü iki saniyeyi aştı. VM matrisi altı saniyelik bütçe kullanınca kontrol geçti. Uygulama ve taslakların varsayılan süresi iki saniye olarak kaldı.

## Tekrar çalıştırma

Arşivin açıldığı Object-Studio dizininde, grafik oturumuyla aynı kullanıcıdan çalıştırın. JAR yolunu mevcut Linux kurulumuna göre değiştirin.

```bash
export OBJECT_STUDIO_SIKULIX_JAR=/opt/sikulix/sikulixide-2.0.5.jar
bash tools/sikulix.sh --drafts
bash tools/sikulix.sh --catalog-drafts
```

İlk komut 34 genel taslağı, ikinci komut paketle gelen `playground_objects_lib` sözlüklerini ve `object_studio_catalog_checks` fonksiyonlarını kullanır. `combobox_item` ayrı bir nesne oluşturmaz. Bu kontrol üst açılır listenin katalog değişkenini ve genel öğe taslağını kullanır. Katalogda aynı türden birden çok nesne bulunabilir. Test her tür için belirlenmiş bir nesne seçer. Tüm katalog fonksiyonlarını tek tek çağırmaz.

Özel `Coverage` sekmesi yalnızca bu sınamalarda açılır. Normal JavaFX örneğinin JAR’ı değişmeden ayrı bir `draft-gallery.jar` yüklenir. Çalışırken örnekleri kapatmayın. Sonuçlarda her satırın durumu ve `MATRIX` JSON özeti yer alır. Başarılı bitiş satırı `PASS 34 templates x 2 fixtures` olmalıdır. SikuliX paket içinde dağıtılmaz.
