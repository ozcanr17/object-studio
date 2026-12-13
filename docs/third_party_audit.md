# Açık kaynak masaüstü örnekleriyle sağlayıcı testi

13 Aralık 2026’da [Qt Widget Gallery](https://doc.qt.io/qtforpython-6.8/examples/example_widgets_widgetsgallery.html) ve [OpenJFX Hello örnekleri](https://github.com/openjdk/jfx11u/tree/11.0.2%2B1/apps/toys/Hello/src/main/java/hello) Windows x64 ve CentOS Linux 8.0.1905 X11 üzerinde çalıştırıldı. Qt örneği PySide6 Essentials 6.8.3 ve Python 3.11 ile, JavaFX örnekleri Temurin 11.0.33.1 ve OpenJFX 11.0.2 ile çalıştı. PyPI wheel dosyaları geçici dizine açıldı. Özgün Java kaynakları geçici dizine derlendi. Sistem kurulumu veya genel yapılandırma değişikliği yapılmadı.

Ürün sağlayıcıları ve nesne normalleştirmesi kullanıldı. Test düzeneği yalnızca kendi başlattığı PID’ye bağlandı. Object Studio’nun normal pencere seçicisinin Gallery’yi iki ortamda ve HelloSlider’ı Windows’ta reddettiği de kaydedildi. Ürünün hedef kısıtı ve kaynak kodu bu çalışma sırasında değiştirilmedi. Parola alanlarına işlem yapılmadı ve değerleri rapora alınmadı.

## Qt Widget Gallery

| Deneme | Windows UI Automation | CentOS AT-SPI |
|---|---|---|
| İlk görünüm | 44 normalleştirilmiş nesne | 44 normalleştirilmiş nesne |
| Metin düzenleyici | Yazma ve temizleme, geri okuma ile doğrulandı | Yazma ve temizleme, geri okuma ile doğrulandı |
| Yatay kaydırıcı | Değer 3 olarak atandı ve okundu | Değer 3 olarak atandı ve okundu |
| List sekmesi | Öğenin seçimi ve geri okuması geçti | Öğenin seçimi ve geri okuması geçti |
| Table sekmesi | 10 × 10 tabloda 100 hücrenin tamamı okundu | 10 × 10 tabloda 100 hücrenin tamamı okundu |
| Disable widgets | İşaretleme ve kaldırma geçti | Durum okundu. Mevcut işlem kuralı belirsizlik nedeniyle çağrı yapmadı |

CentOS’ta Disable widgets nesnesi Toggle, Press ve SetFocus işlemlerini yayımladı. Object Studio, Toggle ve Press ikisini de etkinleştirme adayı olarak gördüğü için işlemi açmadı. Yalnızca deneme düzeneğinde tam Toggle eylemi seçildiğinde işaretleme ve kaldırma geri okumayla doğrulandı. v0.1.1 sürümünde onay kutusu ve aç/kapat düğmesi için tekil Toggle önceliği eklendi. Birim testi ve proje Qt laboratuvarında doğrulama yapıldı. Gallery deneyi bu değişiklikten sonra tekrarlanmadı.

## OpenJFX Hello örnekleri

| Örnek | Windows UI Automation sonucu |
|---|---|
| HelloButton | Click Me çağrıldı. Örneğin kendi çıkışında tıklama olayı görüldü |
| HelloTextField | Başlıksız pencere PID ile bulundu. Normal metin alanına yazıldı, alan temizlendi ve iki sonuç okundu |
| HelloCheckBox | İki durumlu kutu işaretlendi ve işareti kaldırıldı. İki sonuç da okundu |
| HelloSlider | Sekiz kaydırıcı gözlendi. 0–180 aralığıyla ayırt edilen kaydırıcı 30’a getirildi ve geri okundu |
| HelloListView | İlk listede 199 seçenek görüldü. Tekil bir öğe seçildi ve seçim geri okundu |
| HelloComboBox | Yedi açılır kutu gözlendi. Kapalı kutularda değer ve aç/kapat örüntüleri vardı. Seçim örüntüsü ve seçilebilir öğeler yayımlanmadığı için seçim yapılmadı. Açık açılır menü bu koşumda sınanmadı |
| HelloTableView | 40 satır ve 5 sütun bildirildi. UI Automation taramasında 200 hücrenin 50’si okunabildi. Doğrudan hücre düzenleme sınanmadı |

CentOS’ta yedi OpenJFX örneğinin her birinde X11 penceresi bulundu. AT-SPI yalnızca pencere kökünü verdi ve hiçbir alt nesne sunmadı. Bu nedenle bu koşullarda iç denetimlere okuma veya değiştirme işlemi yapılamadı. Bu sonuç standart OpenJFX örneklerine aittir. [Erişilebilir JavaFX laboratuvarı](direct_desktop.md) ayrı bir yöntem kullanır.

Yerel test kayıtları .evidence/external-example-audit/results.json ve .evidence/external-example-audit/provenance.json dosyalarındadır. Geçici uygulama dosyaları ve wheel açılımları testten sonra kaldırıldı.
