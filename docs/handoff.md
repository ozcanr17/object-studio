# Object Studio teslimi

11 Aralık 2026 · Windows x64 masaüstü doğrulaması

```powershell
.\start.bat
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m tests.windows_gui
```

Uygulamada bir fixture seçin ve **Launch** → **Scan Window** ile başlayın. Live Capture sırasında yeni sekmelere geçin ve uzun listeleri kaydırın. **Stop Capture** → **Apply Merge** ile gözlemleri kataloğa alın. Export akışında **Export Selected** veya **Generate Project** → **Destination** → **Save Export** sırasını izleyin.

## Windows kabul matrisi

| Kriter | Durum | Gerçek kanıt |
|---|---|---|
| ENV-01 | PASS (Windows) · NOT RUN (hedef Linux VM’leri) | Windows 11 Home x64, Python, Qt ve Java ölçüldü. WSL envanteri ayrıca alındı. |
| ENV-02 | PASS | Onaylı proje ortamı `.venv` ve `.tools`. OS Python’u ve yürütme ilkesi değişmedi. |
| LAB-01 | PASS | `playground/java/build.ps1 -JavaHome <JDK11>` JAR üretti. Temurin 11.0.33.1 ile `java -jar playground/java/build/playground.jar --self-test` geçti. |
| LAB-02 | BLOCKED (WSL) · NOT RUN (hedef Linux VM’leri) | `python3 playground/gtk/playground.py`, WSL’de GTK 3 introspection namespace’i yok uyarısı verdi. |
| LAB-03, WIN-02 | PASS | Qt UI Automation ve Swing Java Access Bridge ayrı ayrı fixture süreçlerinden okundu. Swing Name değeri, 64 liste seçeneği ve 160 tablo hücresi gözlendi. |
| LAB-04 | PASS (Windows) | Gerçek Qt ve Swing fixture pencereleri açıldı. İki `--self-test` de text, radio, checkbox, toggle, combo, liste, tablo, validation, gecikmeli bileşen, canvas ve reset davranışlarını doğruladı. |
| WIN-01, GUI-01 | PASS | `python -m tests.windows_gui` gerçek Studio, Qt ve Swing pencerelerinde çalıştı. Temalar, splitter, arama, rol filtresi ve alias düzenleme doğrulandı. |
| GUI-02 | PASS (1280×720 ve %150) · NOT RUN (fiziksel 4K) | 1280×720 istemci alanı açık ve koyu temada incelemeye alındı. `QT_SCALE_FACTOR=1.5` ile `python -m tests.windows_gui --scaled-layout`, 1920×1080 fiziksel masaüstünde gerçek pencereyi doğruladı. |
| GUI-03 | PASS | Arka plan taraması iptal edildi ve kapalı ikinci pencere hatası Inspector altında gösterildi. |
| CAP-01, CAP-02 | PASS | Harness PID’sine göre Windows kökü seçildi. Pick gerçek fixture tıklamasını yakaladı ve kapsam dışına geçildiğinde iptal oldu. Scan gözlenen Qt değerlerini döndürdü. |
| CAP-03, CAP-04 | PASS | Live Capture yeni sekmeleri, 64 kaydırılan seçenek etiketini ve açılan ikinci pencereyi topladı. Tekrar gezinim duplicate oluşturmadı. Kullanıcı alias’ı merge sonrasında korundu. |
| CAP-05, MOD-03 | PASS | Gizli Swing bileşenleri, Qt disabled alanı, henüz oluşturulmayan Advanced alanları ve kaldırılıp geri eklenen nesne ayrı durumlar verdi. Renk unknown, canvas içindeki çizimler unsupported kaldı. |
| MOD-01, MOD-02, MOD-04 | PASS | Ayrı pencere ve panellerdeki Name gözlemleri, tam Unicode metin ve fixture/kapsam/rol temelli alias doğrulandı. |
| EXP-01, EXP-02 | PASS | GUI’de tekli ve çoklu seçim, pencere, seçili/tüm gözlenen seçenek ve proje önizlemesi. JSON, Python ve örnek dosyaları doğru yollara yazıldı. Native konum ve onay diyaloğu yanıtları testte kontrollü olarak verildi. |
| EXP-03, EXP-04, EXP-05 | PASS | Birim testinde locator ve alias çakışması, kilit, dışarıdan dosya değişimi, manuel kod ve CRLF koruması, yedek, deterministik tekrar. GUI testi mevcut katalog için diff ve yedek üretti. |
| RUN-01, XPL-05 | PASS | Python kaynak başlangıcı `start.bat`. Swing JAR’ı Java’ya özel build ile üretildi. |
| RUN-02 | PASS (uygulama süreci) | Windows tam GUI testi Python `socket.*` işlemlerini reddeden audit hook ile tekrar geçti. UI Automation, Java Access Bridge ve dışa aktarma yerel çalıştı. Fiziksel ağ kesintisi yapılmadı. |
| XPL-01 | PASS (ortak kod) | Windows CPython 3.6.8 taşınabilir yorumlayıcısı 14 Python dosyasını parse etti ve 8 birim testi geçti. Windows CPython 3.11.7’de 8 birim test ve masaüstü testi geçti. RHEL 3.6 GUI çalışması ayrı doğrulama gerektirir. |
| XPL-02, DOC-01 | PASS | Ayrı Windows wheel, Linux wheel/RPM manifestleri, kurulum ve başlangıç belgeleri eklendi. |
| XPL-03 | PASS (Windows ve WSL ortak çekirdek) · NOT RUN (hedef Linux VM’leri) | Sabit zamanlı Türkçe test girdisinin JSON, Python ve örnek dosyaları Windows ve WSL Ubuntu arasında SHA-256 ile eşleşti. Jython 2.7.4, Java 11 altında üretilen modülleri yükledi ve Unicode seçenekle örnek fonksiyonu çalıştırdı. |
| XPL-04 | PASS (Windows ve WSL ortak yükleme) | Ürün gözlemleri kaynak adına göre etiketlendi. Fixture oracle’ı ve sentetik birim test girdileri yalnız testlerde kullanıldı. Linux ortak çekirdek testleri Windows adaptörlerini yüklemeden geçti. |

## Linux durumları

| Ortam ve özellik | Durum | Kanıt |
|---|---|---|
| RHEL 8.10 ve CentOS, LNX-01 | NOT RUN | Hedef VM ve X11 masaüstü erişimi bu oturumda bulunmadı. |
| RHEL 8.10 ve CentOS Qt/Swing/GTK AT-SPI, LNX-02 | NOT RUN | Aynı kaynak ağacı ve AT-SPI/X11 adaptörü mevcut. Her fixture ayrı hedef oturumda denenmeli. |
| Ubuntu WSL Studio ve Qt | BLOCKED | `bash start.sh` PyQt5 eksikliğini bildirdi. |
| Ubuntu WSL Swing ve GTK | BLOCKED | WSL’de Java/Javac ve GTK 3 namespace’i yok. |
| Ubuntu WSL katalog ve export | PASS | `python3 -m unittest discover -s tests -v`, 8 test. `bash -n` başlangıç ve Java build kabuk dosyalarını kabul etti. |

Linux masaüstü doğrulamasında [offline kurulum](offline_setup.md) adımlarıyla doğrudan hedef dağıtımda envanter alın. Qt, Swing ve GTK için pencere açma, scan, Live Capture ve özellik desteğini ayrı kaydedin. Swing için hedef JDK ve Java–ATK köprüsü birlikte ölçülmelidir.

## Yerel kanıt

- [Koyu tema, 1280×720](../.evidence/windows-dark-1280.png) ve [açık tema, 1280×720](../.evidence/windows-light-1280.png).
- [%150 ölçekli pencere](../.evidence/windows-scale-150.png), [proje dosyası diff’i](../.evidence/windows-project-preview.png) ve [Swing Java Access Bridge Inspector](../.evidence/windows-swing-accessibility.png).
- [Windows GUI test kaydı](../.evidence/windows-gui.log).

Ekran görüntüleri incelendikten sonra Explorer kolon oranı, durum sütunu, seçili rolün okunabilirliği ve export önizleme akışı düzeltildi. Sonraki masaüstü testinde düzeltilen görünüm ve akış tekrar kullanıldı. Yerel Git geçmişi başlangıç belgeleri, fixture’lar, ortak çekirdek, erişilebilirlik, GUI ve teslimi ayrı commit’lerde tutar.
