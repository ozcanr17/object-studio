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
<h2>Object Studio nasıl kullanılır?</h2>
<p>Örnek bir masaüstü penceresindeki düğmeleri, metin alanlarını ve diğer bileşenleri bulun.
Tablodaki kayıtları düzenleyip bir test kataloğuna aktarın.</p>

<h3>1. Bileşenleri bulun</h3>
<p><b>Örneği Aç</b> ile bir test penceresi başlatın. <b>Tıklayarak Seç</b>’e basıp açık
örnekte bir bileşene tıklayın. Bileşen katalogda varsa seçilir, ilk kez bulunuyorsa listeye
eklenir. <b>Katalog Aç</b> ile kaydedilmiş bir kataloğu inceleyebilirsiniz.</p>

<h3>2. Ağaçta bulun ve inceleyin</h3>
<p>Aramaya bir etiket, Python adı, pencere veya sekme yazın. Tür filtresiyle
örneğin yalnızca düğmeleri gösterin. Soldan pencereyi ve sekmeyi açıp bileşeni seçin.
Sağda <b>Python adı</b>, özellikler, seçenekler ve teknik seçici görünür. <b>Tablo Görünümü</b>
sütunlu listeyi açar. <b>Göster</b> açık örnek penceredeki bileşeni sarı çerçeveyle işaretler.
Süreyi Ayarlar’dan değiştirebilirsiniz. Birden fazla öğe seçmek için Ctrl veya Shift tuşunu kullanın.
<b>Oku</b> düğmesinin güncel sonucu sağ panelde, bileşen adının altında görünür.</p>
<p><b>Python adı</b> alanını düzenleyince onay ve vazgeçme simgeleri görünür.
<b>Özellikler</b> sekmesi, okunan renklerin hex kodunu ve yaklaşık renk ailesini gösterir.</p>

<h3>3. Birden fazla sekmeyi tarayın</h3>
<p><b>Canlı Tarama</b>’ya basıp ekrandaki örnek pencereye tıklayın. Sekmeleri, iç içe
sekmeleri ve ana pencereden açtığınız ikincil pencereleri gezin. Alt çubukta bulunan
tekil bileşen sayısı güncellenir.
Bulunan bileşenler tarama sırasında doğrudan listeye eklenir. <b>Taramayı Durdur</b> taramayı bitirir.
Bir sekme ilk kez açılana kadar içindeki bileşenler taranmamış olabilir.</p>

<h3>4. Tablo verisini kullanın</h3>
<p>Bir tablo seçince <b>Tablo Verisi</b> açılır. Başlığa tıklayarak yerel sıralama yapın.
<b>Satır</b> ve <b>Sütun</b> alanlarına özgün kaynak numaralarını yazıp <b>Git</b>’e basın.
Seçili hücreyi ya da görüntülenen tabloyu CSV veya JSON olarak panoya kopyalayabilirsiniz.
Tamlık göstergesi, okunabilen hücre sayısını bildirir.</p>

<h3>5. Kataloğu dışa aktarın</h3>
<p><b>Dışa Aktar…</b> ile proje adını girin. <b>Klasör Seç</b> ile değişiklikleri inceleyip
<b>Kaydet</b>’e basın. Tüm kataloğu, pencereyi veya seçili bileşenleri bir nesne dosyasına
aktarabilirsiniz. <b>Katalog Aç</b> ile dosyayı daha sonra yeniden açabilirsiniz.</p>

<h3>Klavye kısayolları</h3>
<p><b>Ctrl+F</b> Ara &nbsp; · &nbsp;
<b>Ctrl+P</b> Tıklayarak seç &nbsp; · &nbsp; <b>Ctrl+L</b> Canlı tarama<br>
<b>Ctrl+O</b> Katalog aç &nbsp; · &nbsp;
<b>F2</b> Python adını düzenle &nbsp; · &nbsp; <b>Ctrl+E</b> Seçileni önizle
&nbsp; · &nbsp; <b>Esc</b> Taramayı iptal et &nbsp; · &nbsp; <b>F1</b> Yardım</p>
"""
