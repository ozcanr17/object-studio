"""Turkish presentation strings. Catalog values and generated files keep their original format."""

import re


ROLES = {
    "button": "Düğme", "label": "Etiket", "textbox": "Metin alanı",
    "textarea": "Çok satırlı metin", "checkbox": "Onay kutusu", "radio": "Seçim düğmesi",
    "combobox": "Açılır liste", "list": "Liste", "table": "Tablo", "toggle": "Aç/kapat düğmesi",
    "spinbox": "Sayı alanı", "date": "Tarih seçici", "canvas": "Çizim alanı", "cell": "Hücre", "menu": "Menü",
    "menuitem": "Menü öğesi", "listitem": "Liste öğesi", "header": "Başlık", "image": "Görsel",
    "link": "Bağlantı", "hyperlink": "Bağlantı", "slider": "Kaydırıcı", "tree": "Ağaç",
    "treeitem": "Ağaç öğesi", "split_button": "Bölünmüş düğme", "custom": "Özel bileşen",
    "document": "Belge", "progressbar": "İlerleme çubuğu",
}
STATES = {
    "observed": "Gözlemlendi", "hidden": "Gizli", "unavailable": "Erişilemiyor",
    "unknown": "Bilinmiyor", "unsupported": "Desteklenmiyor", "ambiguous": "Belirsiz",
    "disabled": "Devre dışı", "supported": "Destekleniyor",
}
CHANGES = {"Added": "Eklendi", "Updated": "Güncellendi",
           "Unavailable": "Erişilemiyor", "Ambiguous": "Belirsiz"}
SCOPES = {
    "Settings Window": "Ayarlar penceresi", "Secondary Window": "İkinci pencere",
    "General": "Genel", "Appearance": "Görünüm", "Lists": "Listeler",
    "Validation": "Doğrulama", "Advanced": "Gelişmiş", "Graphics": "Çizimler",
}
SOURCES = {
    "Local fixture model": "Örnek uygulamanın yerel veri modeli",
    "real · Windows UI Automation": "Canlı · Windows UI Automation",
    "real · Windows Java Access Bridge": "Canlı · Windows Java Access Bridge",
    "real · Linux AT-SPI": "Canlı · Linux AT-SPI",
    "No accessible color value": "Erişilebilirlik kaynağı renk değeri sunmadı.",
    "Approximate sRGB color family": "Yaklaşık sRGB renk ailesi",
    "Painted shapes have no accessible nodes": "Çizilen şekiller ayrı bileşen olarak okunamıyor.",
    "Accumulated accessibility observations": "Tarama sırasında gözlemlenen seçenekler",
    "Indeterminate toggle": "Anahtarın durumu belirsiz",
}
FIELDS = {
    "class": "Sınıf", "value": "Değer", "enabled": "Etkin", "visible": "Görünür",
    "selected": "Seçili", "selection": "Seçim", "read_only": "Salt okunur", "rows": "Satır sayısı",
    "columns": "Sütun sayısı", "foreground": "Ön plan rengi", "background": "Arka plan rengi",
    "caption_method": "Etiket ilişkisinin kaynağı", "apply_confirmation": "Apply doğrulaması",
    "applied_value": "Doğrulanan son değer",
    "border": "Kenarlık", "shapes": "Şekiller", "options_coverage": "Seçenek kapsamı",
}
ERRORS = {
    "This host has no fixture accessibility adapter.": "Bu sistemde örnek uygulamaları tarama desteği bulunamadı.",
    "Unavailable fixture for this host.": "Bu örnek uygulama bu sistemde kullanılamıyor.",
    "Build the Swing fixture with playground/java/build first.":
        "Swing örneğini önce playground/java/build komut dosyasıyla hazırlayın.",
    "Java 11 is required for the Swing fixture.": "Swing örneğini açmak için Java 11 gerekiyor.",
    "The selected fixture exited. Launch a new session.": "Örnek uygulama kapandı. Örneği yeniden açın.",
    "The accessibility backend returned no fixture components.": "Erişilebilir bileşen bulunamadı.",
    "No accessible fixture element is present at this point.": "Tıklanan konumda erişilebilir bileşen yok.",
    "Multiple accessible elements overlap this point. Scan the window to inspect them.":
        "Bu konumda birden fazla bileşen var. Bileşenleri ayırt etmek için pencereyi tarayın.",
    "The backend did not expose a fixture accessibility tree.": "Örnek pencerenin bileşenleri okunamadı.",
    "Fixture window is closed, unavailable or ambiguous.": "Seçilen pencere kapalı, erişilemiyor veya ayırt edilemiyor.",
    "Accessibility scan timed out.": "Tarama zaman aşımına uğradı. Yeniden deneyin.",
    "Accessibility scan failed.": "Pencere taranamadı.",
    "A Java accessibility node became unavailable during scan.": "Tarama sırasında bir Java bileşenine erişim kesildi.",
    "Java accessibility tree exceeded the scan limit.": "Java bileşen ağacı tarama sınırını aştı.",
    "AT-SPI tree exceeded the scan limit.": "AT-SPI bileşen ağacı tarama sınırını aştı.",
    "An AT-SPI node disappeared during scan. Scan again.": "Tarama sırasında bir bileşen kayboldu. Yeniden tarayın.",
    "An AT-SPI child became unavailable.": "AT-SPI bir alt bileşeni okuyamadı.",
    "X11 pointer is unavailable.": "X11 işaretçisinin konumu okunamadı.",
    "The fixture process no longer owns this window.": "Pencere artık örnek uygulamaya ait değil.",
    "Fixture PID did not match the window.": "Pencere örnek uygulamanın işlemiyle eşleşmedi.",
    "BLOCKED · the 64-bit Java Access Bridge DLL is unavailable in the fixture JDK.":
        "Örnek uygulamanın JDK’sında 64 bit Java Access Bridge DLL dosyası bulunamadı.",
    "BLOCKED · Windows Java Access Bridge did not register the harness Swing window.":
        "Java Access Bridge, Swing örneğinin penceresini kaydetmedi.",
    "BLOCKED · PyAT-SPI is unavailable for the active Python interpreter.":
        "Kullanılan Python ortamında PyAT-SPI bulunamadı.",
    "BLOCKED · the AT-SPI desktop registry is unavailable.": "AT-SPI masaüstü kaydına erişilemiyor.",
    "BLOCKED · AT-SPI did not expose a unique harness fixture window.": "AT-SPI, örnek pencereyi tekil olarak bulamadı.",
    "BLOCKED · fixture picking requires an X11 display.": "Tıklayarak seçim yapmak için X11 oturumu gerekiyor.",
    "BLOCKED · the X11 display could not be opened.": "X11 ekranına erişilemedi.",
    "Unsupported Object Studio catalog format.": "Bu dosya desteklenen bir Object Studio kataloğu değil.",
    "Catalog components must be a list.": "Katalogdaki bileşenler bir liste olmalıdır.",
    "Invalid fixture component in catalog.": "Katalogda geçersiz bir örnek bileşen var.",
    "Select at least one fixture component.": "En az bir bileşen seçin.",
    "The existing Python file needs one intact Object Studio generated section.":
        "Mevcut Python dosyasında Object Studio’nun oluşturduğu bölüm veya bölüm işaretleri eksik.",
    "Use an export destination without redirected files.": "Yönlendirilmiş dosya içermeyen bir kayıt klasörü seçin.",
    "An export is already in progress in this directory.": "Bu klasörde başka bir dışa aktarma işlemi sürüyor.",
}
ALIAS_ERRORS = {
    "locator matches multiple elements": "seçici birden fazla bileşenle eşleşiyor",
    "enter a valid snake_case alias": "küçük harf, rakam ve alt çizgiyle geçerli bir Python adı yazın",
    "invalid option alias": "seçeneğin Python adı geçersiz",
}


def error_text(message):
    lines = []
    for line in message.splitlines():
        if line in ERRORS:
            lines.append(ERRORS[line])
            continue
        name, separator, issue = line.rpartition(" · ")
        if separator and issue in ALIAS_ERRORS:
            lines.append("{} · {}".format(name, ALIAS_ERRORS[issue]))
            continue
        aliases = re.fullmatch(r"(\d+) aliases collide", issue)
        if separator and aliases:
            lines.append("{} · bu Python adını {} kayıt kullanıyor".format(name, aliases[1]))
            continue
        changed = re.fullmatch(r"File changed since preview: (.*)", line)
        options = re.fullmatch(r"Multiple observed options share the label '(.*)'\.", line)
        if changed:
            lines.append("Dosya önizlemeden sonra değişti. Yeniden önizleyin. · " + changed[1])
        elif options:
            lines.append("Birden fazla seçenek aynı etiketi taşıyor. · " + options[1])
        else:
            lines.append(line)
    return "\n".join(lines)


HELP = """
<h2>Object Studio kullanım rehberi</h2>
<p>Solda bulduğunuz bileşenler, sağda seçili bileşenin ayrıntıları yer alır. Katalog,
bulduğunuz bileşenlerin etiketlerini, konumlarını ve okunabilen verilerini saklar.</p>

<h3>1. İlk bileşeninizi bulun</h3>
<p><b>Qt örnek uygulaması</b> seçiliyken <b>Örneği Aç</b>’a basın.
Object Studio’da <b>Tıklayarak Seç</b>’e (Ctrl+1), ardından örneğin <b>General</b>
sekmesindeki <b>Name</b> metin kutusuna tıklayın. Bileşen ilk kez bulunuyorsa kataloğa
eklenir, kaydı zaten varsa doğrudan seçilir. <b>Göster</b> düğmesi açık sekmedeki tekil
eşleşmeyi sarı çerçeveyle işaretler. Vurgu süresini dişli simgesindeki <b>Ayarlar</b>’dan
değiştirebilirsiniz.</p>

<h3>2. Bir pencereyi keşfedin</h3>
<p><b>Canlı Tarama</b>’ya (Ctrl+2) basıp örneğin ana penceresine tıklayın. <b>Lists</b>
ve <b>Advanced</b> gibi sekmeleri ve içlerindeki sekmeleri açın. <b>General</b>’daki
<b>Open Secondary Window</b> düğmesiyle açılan ikinci pencereyi de gezin.
Bulunan bileşenler listeye eklenirken alt çubuktaki sayı güncellenir. İşiniz bitince
<b>Taramayı Durdur</b>’a (Ctrl+2) basın. Bazı bileşenler sekme ilk açıldığında oluşur.</p>

<h3>3. Kaydı inceleyin ve adlandırın</h3>
<p>Aramada etiket, değer, Python adı veya pencere ve sekme adını kullanın. <b>Tüm türler</b>
menüsünden bir tür seçerek sonucu daraltın. Görünüm seçicisindeki <b>Ağaç</b> pencere ve
sekme ilişkilerini, <b>Tablo</b> bileşenleri sütunlar halinde gösterir. Ctrl ile ayrı
kayıtlar, Shift ile aralık seçebilirsiniz.</p>
<p><b>Etiket</b> örnekten okunan addır. <b>Seçici</b> bileşeni tekrar bulmak için pencere,
sekme, tür ve erişilebilirlik bilgilerini kullanır. <b>Python adı</b> ise katalogda
seçtiğiniz takma addır. F2 ile ad alanına geçin. Turuncu metin kaydedilmemiş değişikliği
gösterir. Onay simgesi veya Enter kaydeder, geri alma simgesi veya Esc taslağı bırakır.
Aynı adı başka kayıt kullanıyorsa alan kısa süre kırmızı olur ve nedenini gösterir.
Kopyalama simgesi kayıtlı adı alır. Pencere veya sekme adını değiştirmek için ağaçta
sağ tıklayıp <b>Yeniden Adlandır</b>’ı seçin.</p>
<p><b>Özellikler</b> sekmesinde değerleri ve kaynaklarını inceleyin. Örneğin bir
renk koduyla birlikte yaklaşık renk ailesi görünür. <b>Gizli</b> bileşen o anda ekranda
görünmez. <b>Bilinmiyor</b> bir değerin doğrulanamadığını, <b>Desteklenmiyor</b> kaynağın
o bilgiyi sunmadığını gösterir.</p>

<h3>4. Okuyun, değiştirin ve sonucu doğrulayın</h3>
<p>Tarama bittikten sonra <b>Name</b> bileşenine dönün. Sağ üstteki <b>Yaz</b> ile
bir metin girip <b>Metni Uygula</b>’ya basın. <b>Oku</b> ile kutunun güncel değerini
bileşen başlığının altında görün. <b>Apply</b> düğmesini seçip <b>Tıkla</b>’yı kullanın,
sonra <b>Status</b> alanını okuyun. <b>Applied:</b> ile başlayan sonuç örneğin
değeri uyguladığını doğrular. <b>Metni Uygula</b> kutudaki metni değiştirir, örnekteki
<b>Apply</b> düğmesi ise ayarı onaylar.</p>
<p>Sağ üstteki komutlar seçili bileşene göre değişir. Örneğin metin kutusunda <b>Sil</b>,
onay kutusunda <b>İşaretle</b> ve <b>Kaldır</b>, listede <b>Seç</b> kullanılabilir.
Pasif, kapalı sekmede kalan veya birden fazla hedefle eşleşen kayıtlar değiştirilemez.
Bir işlem sırasında sorun olursa <b>İşlem Geçmişi</b>’ndeki uyarıyı inceleyin.</p>

<h3>5. Seçenekleri ve tablo hücrelerini bulun</h3>
<p><b>Seçenekler</b> sekmesi okunabilen liste öğelerini gösterir. Arama alanına bir
parça yazıp eşleşen öğeleri ve sayısını görün. Arama yalnızca bu bölümün görünümünü
filtreler. <b>Seç</b> komutunun açılır menüsünde aynı anda en fazla 10 seçenek görünür.
Diğerlerine fare tekerleği, kaydırma çubuğu veya yön tuşlarıyla ulaşın. İstediğiniz
öğeyi seçip <b>Seçimi Uygula</b>’ya basın.</p>
<p><b>Tablo Verisi</b> sekmesinde sütun başlığına tıklamak Inspector’daki görünümü sıralar.
<b>Satır</b> ve <b>Sütun</b> alanlarına 1’den başlayan özgün kaynak numaralarını girip
<b>Git</b>’e basın. Hücre değerini veya tablo verisini CSV ve JSON olarak panoya
kopyalayabilirsiniz. Kapsam göstergesi kaç hücrenin okunabildiğini bildirir.</p>

<h3>6. Kataloğu kaydedin ve yeniden açın</h3>
<p><b>Dışa Aktar</b> sayfasında kapsamı seçin. <b>Önizle</b> ile proje adını girin,
<b>Klasör Seç</b> ile dosya değişikliklerini inceleyin ve <b>Kaydet</b>’e basın.
Örneğin <b>deneme</b> projesi <tt>deneme_objects.sikuli/deneme_objects.py</tt>
dosyasını oluşturur. Dosyada ortak katalog bilgileri ve ardından her bileşen için bir
veri satırı bulunur. <b>Katalog Aç</b> (Ctrl+O) ile daha sonra örnek pencereyi açmadan
bu dosyayı inceleyebilirsiniz.</p>

<h3>Okuma ve değiştirme nasıl çalışır?</h3>
<p>Object Studio bileşenleri yerel erişilebilirlik ağacından okur. Windows’ta Qt için
UI Automation, Swing için Java Access Bridge kullanır. Linux’ta bu görev AT-SPI’ye
aittir. Okunabilen alanlar sağlayıcıya ve bileşene bağlıdır.</p>
<p><b>Oku</b> güncel bir tarama yapar. Değiştirme işlemlerinde Object Studio önce
tek bir hedefi doğrular, sonra isteği örneğe ait geçici yerel oturum üzerinden iletir.
Qt veya Swing örneği kendi bileşenini değiştirir. Object Studio ardından açık örnek
pencerelerini yeniden okuyarak sonuçları günceller. Uygun bağımlılıklar hazırlandığında
bu akış ağsız makinede çalışır. Canlı işlemlerin kapsamı Object Studio’nun başlattığı
proje içi Qt ve Swing test örnekleridir.</p>

<h3>Klavye kısayolları</h3>
<p><b>Ctrl+1</b> Tıklayarak seç &nbsp; · &nbsp; <b>Ctrl+2</b> Canlı taramayı başlat veya durdur<br>
<b>Ctrl+F</b> Aramaya geç &nbsp; · &nbsp; <b>Ctrl+O</b> Katalog aç &nbsp; · &nbsp;
<b>Ctrl+E</b> Dışa aktarmayı önizle<br>
<b>F2</b> Seçili bileşenin Python adını düzenle &nbsp; · &nbsp; <b>Enter</b> Adı kaydet<br>
<b>Esc</b> Ad taslağını, bekleyen seçimi veya taramayı iptal et &nbsp; · &nbsp; <b>F1</b> Yardımı aç</p>
"""
