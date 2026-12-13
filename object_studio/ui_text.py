"""Presentation labels, error messages and the two offline help pages."""

from html import escape
import re
import unicodedata

from .catalog import observed, option_names, property_value, suggestion
from .i18n import language, translate


def search_text(text):
    value = unicodedata.normalize("NFKD", text.casefold().replace("ı", "i"))
    return "".join(character for character in value if not unicodedata.combining(character))


ROLES = {
    "window": "Pencere",
    "tabitem": "Sekme",
    "button": "Düğme", "label": "Etiket", "textbox": "Metin alanı",
    "textarea": "Çok satırlı metin", "checkbox": "Onay kutusu", "radio": "Seçim düğmesi",
    "combobox": "Açılır liste", "comboboxlist": "Kaydırılabilir açılır liste",
    "list": "Liste", "table": "Tablo", "toggle": "Aç/kapat düğmesi",
    "spinbox": "Sayı alanı", "date": "Tarih seçici", "canvas": "Çizim alanı", "cell": "Hücre", "menu": "Menü",
    "menuitem": "Menü öğesi", "listitem": "Liste öğesi", "header": "Başlık", "image": "Görsel",
    "link": "Bağlantı", "hyperlink": "Bağlantı", "slider": "Kaydırıcı", "tree": "Ağaç",
    "treeitem": "Ağaç öğesi", "split_button": "Bölünmüş düğme", "custom": "Özel nesne",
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
REVIEW = {
    "missing_label": ("Eksik etiket", "Sağlayıcı etiket vermedi. Katalog etiketi oluşturmak için Ad Öner’e basın."),
    "missing_alias": ("Eksik Python adı", "Ad Öner’i kullanın veya Python adını girin."),
    "invalid_alias": ("Geçersiz Python adı", "Küçük harf veya alt çizgiyle başlayan bir Python adı girin."),
    "duplicate_alias": ("Aynı Python adı", "Bu adı birden fazla kayıt kullanıyor. Nesneye benzersiz bir Python adı verin."),
    "ambiguous": ("Belirsiz seçici", "Birden fazla nesne eşleşiyor. Pencereyi, sekmeyi ve grubu karşılaştırın. Adı değiştirmek seçiciyi değiştirmez."),
    "unavailable": ("Erişilemeyen kayıt", "İlgili pencereyi ve sekmeyi açıp canlı taramayı tekrarlayın."),
    "partial_options": ("Eksik liste kapsamı", "Listenin tamamı doğrulanamadı. Listeyi açıp yeniden okuyun."),
    "duplicate_options": ("Tekrarlanan seçenek", "Aynı metinde birden fazla seçenek var. Seçenekleri ve sıralarını kontrol edin."),
    "partial_table": ("Eksik tablo", "Bazı hücreler okunamadı. Tablo verisindeki hücre sayısını kontrol edin."),
}

SOURCES = {
    "AWT render buffer": "Piksel · AWT çizim tamponu",
    "AWT AccessibleComponent": "Erişilebilirlik · AWT",
    "AWT Choice": "Örnek modeli · AWT Choice",
    "Local fixture model": "Örnek uygulamanın yerel veri modeli",
    "Fixture launch settings": "Örnek uygulamanın başlatma bilgileri",
    "Local fixture window API": "Örnek pencerenin yerel API’si",
    "Accessible label": "Erişilebilir etiket",
    "JavaFX fixture model": "Sentetik · JavaFX örnek modeli",
    "JavaFX scene graph": "Sentetik · JavaFX sahne ağacı",
    "real · Windows UI Automation": "Canlı · Windows UI Automation",
    "real · Windows Java Access Bridge": "Canlı · Windows Java Access Bridge",
    "real · Linux AT-SPI": "Canlı · Linux AT-SPI",
    "No accessible color value": "Erişilebilirlik kaynağı renk değeri sunmadı.",
    "Approximate sRGB color family": "Yaklaşık sRGB renk ailesi",
    "Rendered fixture canvas": "Örnek çizim yüzeyinden okundu",
    "Painted shapes have no accessible nodes": "Çizilen şekiller ayrı nesne olarak okunamıyor.",
    "Accumulated accessibility observations": "Tarama sırasında gözlemlenen seçenekler",
    "Indeterminate toggle": "Anahtarın durumu belirsiz",
}
FIELDS = {
    "window_title": "Kaynak pencere başlığı", "window_x": "Sol konum (X)", "window_y": "Üst konum (Y)",
    "window_width": "Pencere genişliği", "window_height": "Pencere yüksekliği",
    "pid": "Örnek işlem kimliği (PID)", "window_pid": "Pencere işlem kimliği", "window_id": "Yerel pencere kimliği",
    "application_id": "Uygulama kimliği", "app_version": "Uygulama sürümü", "root_directory": "Çalışma dizini",
    "accessible_children": "Doğrudan erişilebilir alt nesne sayısı",
    "display_text": "Ekrandaki yazı", "validation_state": "Girdi doğrulaması",
    "minimum": "En düşük değer", "maximum": "En yüksek değer",
    "caption_tooltip": "Etiket ipucu", "tooltip": "Nesne ipucu",
    "rendered_colors": "Çizimden okunan renkler", "foreground": "Ön plan rengi",
    "background": "Arka plan rengi", "border": "Kenarlık",
    "class": "Sınıf", "value": "Değer", "enabled": "Etkin", "visible": "Görünür",
    "selected": "Seçili", "selection": "Seçim", "read_only": "Salt okunur", "rows": "Satır sayısı",
    "expanded": "Açık dallar", "table_visible": "Görünen tablo kapsamı", "region": "Grup bölgesi",
    "measurement_unit": "Geçerli ölçü birimi", "unit_selector": "Birim seçici", "unit_for": "Birim şu değere ait",
    "columns": "Sütun sayısı",
    "caption_method": "Etiket ilişkisinin kaynağı", "apply_confirmation": "Apply doğrulaması",
    "applied_value": "Doğrulanan son değer",
    "availability": "Gözlem durumu",
    "control_variant": "Nesne alt türü",
    "shapes": "Şekiller", "options_coverage": "Seçenek kapsamı",
}
ERRORS = {
    "This host has no fixture accessibility adapter.": "Bu sistemde örnek uygulamaları tarama desteği bulunamadı.",
    "Unavailable fixture for this host.": "Bu örnek uygulama bu sistemde kullanılamıyor.",
    "Build the Swing fixture with playground/java/build first.":
        "Swing örneğini önce playground/java/build komut dosyasıyla hazırlayın.",
    "Java 11 is required for the Swing fixture.": "Swing örneğini açmak için Java 11 gerekiyor.",
    "Java 11 is required to launch the Java samples.": "Java örneklerini açmak için Java 11 gerekiyor.",
    "JAVA_HOME does not point to a Java runtime.": "JAVA_HOME geçerli bir Java çalışma ortamını göstermiyor.",
    "Set OBJECT_STUDIO_JAVAFX_LIB to the JavaFX SDK lib directory.":
        "OBJECT_STUDIO_JAVAFX_LIB değişkenini JavaFX SDK içindeki lib klasörüne ayarlayın.",
    "The JavaFX sample requires a JDK with javac.": "JavaFX örneği için javac içeren bir JDK gerekiyor.",
    "JavaFX runtime is missing. Open the platform archive or set OBJECT_STUDIO_RUNTIME_DIR.":
        "JavaFX çalışma ortamı eksik. Platform arşivini açın veya OBJECT_STUDIO_RUNTIME_DIR değişkenini ayarlayın.",
    "The selected fixture exited. Launch a new session.": "Örnek uygulama kapandı. Örneği yeniden açın.",
    "The accessibility backend returned no fixture components.": "Erişilebilir nesne bulunamadı.",
    "No accessible fixture element is present at this point.": "Tıklanan konumda erişilebilir nesne yok.",
    "Multiple accessible elements overlap this point. Scan the window to inspect them.":
        "Bu konumda birden fazla nesne var. Nesneleri ayırt etmek için pencereyi tarayın.",
    "The backend did not expose a fixture accessibility tree.": "Örnek pencerenin nesneleri okunamadı.",
    "The JavaFX fixture did not publish its model.": "JavaFX örneği veri modelini zamanında yayınlamadı.",
    "Fixture window is closed, unavailable or ambiguous.": "Seçilen pencere kapalı, erişilemiyor veya ayırt edilemiyor.",
    "Accessibility scan timed out.": "Tarama zaman aşımına uğradı. Yeniden deneyin.",
    "Accessibility scan failed.": "Pencere taranamadı.",
    "A Java accessibility node became unavailable during scan.": "Tarama sırasında bir Java nesnesine erişim kesildi.",
    "Java accessibility tree exceeded the scan limit.": "Java nesne ağacı tarama sınırını aştı.",
    "AT-SPI tree exceeded the scan limit.": "AT-SPI nesne ağacı tarama sınırını aştı.",
    "An AT-SPI node disappeared during scan. Scan again.": "Tarama sırasında bir nesne kayboldu. Yeniden tarayın.",
    "An AT-SPI child became unavailable.": "AT-SPI bir alt nesneyi okuyamadı.",
    "X11 pointer is unavailable.": "X11 işaretçisinin konumu okunamadı.",
    "The fixture process no longer owns this window.": "Pencere artık örnek uygulamaya ait değil.",
    "Fixture PID did not match the window.": "Pencere örnek uygulamanın işlemiyle eşleşmedi.",
    "BLOCKED · the 64-bit Java Access Bridge DLL is unavailable in the fixture JDK.":
        "Örnek uygulamanın JDK’sında 64 bit Java Access Bridge DLL dosyası bulunamadı.",
    "BLOCKED · Windows Java Access Bridge did not register the harness Swing window.":
        "Java Access Bridge, Swing örneğinin penceresini kaydetmedi.",
    "BLOCKED · PyAT-SPI is unavailable for the active Python interpreter.":
        "Kullanılan Python ortamında PyAT-SPI bulunamadı. bash setup-linux.sh --check ile denetleyin.",
    "BLOCKED · the AT-SPI desktop registry is unavailable.": "AT-SPI masaüstü kaydına erişilemiyor.",
    "BLOCKED · AT-SPI did not expose a unique harness fixture window.": "AT-SPI, örnek pencereyi tekil olarak bulamadı.",
    "BLOCKED · fixture picking requires an X11 display.": "Tıklayarak seçim yapmak için X11 oturumu gerekiyor.",
    "BLOCKED · the X11 display could not be opened.": "X11 ekranına erişilemedi.",
    "Unsupported Object Studio catalog format.": "Bu dosya desteklenen bir Object Studio kataloğu değil.",
    "Catalog components must be a list.": "Katalogdaki nesneler bir liste olmalıdır.",
    "Invalid fixture component in catalog.": "Katalogda geçersiz bir örnek nesne var.",
    "Select at least one fixture component.": "En az bir nesne seçin.",
    "The existing Python file needs one intact Object Studio generated section.":
        "Mevcut Python dosyasında Object Studio’nun oluşturduğu bölüm veya bölüm işaretleri eksik.",
    "Use an export destination without redirected files.": "Yönlendirilmiş dosya içermeyen bir kayıt klasörü seçin.",
    "An export is already in progress in this directory.": "Bu klasörde başka bir dışa aktarma işlemi sürüyor.",
    "Select at least one available export field.": "Dışa aktarmak için en az bir kullanılabilir alan seçin.",
    "This file contains selected fields. Open an Objects catalog exported with Core or All fields.":
        "Dosya seçili alanları içeriyor. Katalog açmak için Temel alanlar veya Tüm alanlar ile dışa aktarılmış bir dosya seçin.",
}
ALIAS_ERRORS = {
    "locator matches multiple elements": "seçici birden fazla nesneyle eşleşiyor",
    "enter a valid snake_case alias": "küçük harf, rakam ve alt çizgiyle geçerli bir Python adı yazın",
    "invalid option alias": "seçeneğin Python adı geçersiz",
}

EXPORT_FIELD_NAMES = {
    "alias": "Python adı", "label": "Etiket", "display_label": "Katalog etiketi",
    "fixture": "Örnek uygulama", "description": "Katalog açıklaması", "window": "Pencere",
    "tab": "Sekme", "panel": "Grup", "role": "Tür", "source": "Kaynak", "observed_at": "Gözlem zamanı",
    "ambiguous": "Eşleşme belirsizliği", "identity_candidates": "Kimlik adayları",
    "accessible_name": "Erişilebilir ad", "ancestor_names": "Üst öğelerin adları", "fixture_key": "Örnek anahtarı",
    "bounds": "Ekran sınırları", "provider_bounds": "Sağlayıcı sınırları", "runtime_id": "Oturum kimliği",
    "tree_path": "Ağaç yolu", "ancestors": "Üst nesneler", "child_count": "Alt öğe sayısı", "focused": "Odak",
    "options": "Seçenekler", "cells": "Tablo hücreleri", "headers": "Sütun başlıkları",
    "visible_options": "Görünen seçenekler", "ambiguous_options": "Yinelenen seçenekler",
    "caption": "İlişkili etiket", "tab_order": "Sekme sırası", "layout_order": "Ekran sırası",
    "option_aliases": "Seçeneklerin Python adları",
}
EXPORT_FIELD_TIPS = {
    "display_text": ("Denetimin üzerinde görünen, durumla değişebilen yazı.",
                     "Text displayed by the control, which may change with its state."),
    "validation_state": ("Geçersiz, geçerli taslak veya uygulanmış girdi durumu.",
                         "Invalid, valid draft or applied input state."),
    "window_title": ("Örnek pencerenin özgün başlığı. Katalogda görünen ad ayrı saklanır.",
                     "Original fixture window title. The catalog display name is stored separately."),
    "window_x": ("Son gözlenen pencerenin sol ekran konumu.", "Last observed left screen coordinate."),
    "window_y": ("Son gözlenen pencerenin üst ekran konumu.", "Last observed top screen coordinate."),
    "window_width": ("Son gözlenen pencere genişliği.", "Last observed window width."),
    "window_height": ("Son gözlenen pencere yüksekliği.", "Last observed window height."),
    "accessible_children": ("Sağlayıcının doğrudan pencere altında bildirdiği alt nesne sayısı.",
                            "Number of immediate children reported by the window's accessibility provider."),
    "application_id": ("Kayıtlı sentetik örneğin sabit kimliği.", "Stable identity of the registered sample."),
    "pid": ("Başlatıcının doğruladığı örnek süreç kimliği. Oturum boyunca geçerlidir.",
            "Sample process ID verified by the launcher. Valid for the current session."),
    "window_pid": ("Pencere sağlayıcısının bildirdiği sahip süreç kimliği. Oturuma göre değişebilir.",
                   "Owner process ID reported by the window provider. May change between sessions."),
    "window_id": ("Pencere sağlayıcısının bildirdiği anlık kimlik. Linux’ta X11 XID, Windows’ta pencere tanıtıcısı olabilir.",
                  "Transient window identifier reported by the provider, such as an X11 XID or Windows window handle."),
    "app_version": ("Sentetik örneğin bildirdiği uygulama sürümü.", "Application version reported by the fixture."),
    "root_directory": ("Örneğin başlatıldığı yerel çalışma dizini.",
                       "Local working directory used to launch the fixture."),
    "alias": ("Kodda nesneyi adlandırır. Erişilebilirlik seçicisinden ayrıdır.",
              "Names the object in code. It is separate from the accessibility locator."),
    "label": ("Kaynağın bildirdiği özgün etiket. Nesneyi okuyarak tanımaya yarar.",
              "Original label supplied by the source. Use it to recognize the object."),
    "display_label": ("Katalogda gösterilen etiket. Eski kataloglardan gelebilir.",
                      "Display label carried by some older catalogs."),
    "description": ("Katalogda eklenen kullanıcı notu.", "User-authored note in the catalog."),
    "fixture": ("Nesnenin geldiği örnek ve araç takımı. Aynı ada sahip kayıtları ayırmaya yardım eder.",
                "Identifies the sample and toolkit. It helps distinguish records with the same name."),
    "window": ("Nesnenin ait olduğu pencere. Seçici kapsamını daraltır.",
               "Window that owns the object. It narrows the locator's scope."),
    "tab": ("Nesnenin görüldüğü sekme yolu. İç içe sekmeler sırasıyla gösterilir.",
            "Path of the tab where the object was observed, including nested tabs."),
    "panel": ("Nesnenin ait olduğu grup veya panel. Benzer etiketleri ayırmaya yarar.",
              "Group or panel containing the object. It helps distinguish similar labels."),
    "role": ("Nesnenin işlevsel türü. Hangi davranışların beklenebileceğini anlamaya yarar.",
             "Functional control type. It helps identify which behaviors to expect."),
    "source": ("Verinin nereden okunduğunu gösterir.", "Identifies the source that supplied the data."),
    "observed_at": ("Kaydın gözlem zamanı. Eski bir gözlemi ayırt etmeye yarar.",
                    "Time of observation. It helps distinguish an older reading."),
    "availability": ("Kaydın gözlem durumunu bildirir. Örneğin gözlemlendi, gizli veya erişilemedi.",
                     "Observation status of the record, such as observed, hidden or unavailable."),
    "ambiguous": ("Seçicinin birden fazla öğeye işaret edip etmediğini gösterir.",
                  "Indicates whether the locator may match multiple elements."),
    "identity_candidates": ("Gözlemdeki kimlik adayları ve eşleşme sayıları. Seçiciyi değerlendirmek için kullanılır.",
                            "Candidate identifiers and match counts at capture time. Use them to assess the locator."),
    "accessible_name": ("Sağlayıcının nesne için verdiği erişilebilir ad. Seçici girdisi olarak kullanılabilir.",
                        "Provider-assigned accessible name. It can be an input to locator matching."),
    "fixture_key": ("Sentetik örneğin bildirdiği teknik anahtar. Tekil eşleşme kontrolüne yardımcı olur.",
                    "Technical key published by the sample. It helps verify a unique match."),
    "tree_path": ("Anlık erişilebilirlik ağacındaki sıra yolu. Yeni oturumlarda değişebilir.",
                  "Index path in the captured accessibility tree. It can change in a new session."),
    "runtime_id": ("Sağlayıcının çalışma oturumuna ait geçici kimlik. Kalıcı seçici olarak kullanılmaz.",
                   "Temporary provider identifier for the runtime session. Use it for diagnostics."),
    "object_path": ("Sağlayıcının anlık nesne yolu. Oturum teşhisinde kullanılır.",
                    "Provider object path at capture time. Use it for session diagnostics."),
    "bounds": ("Nesnenin gözlem anındaki ekran konumu ve boyutu.",
               "Screen position and size of the object at capture time."),
    "region": ("Grubun son gözlenen ekran bölgesi. Test sırasında güncel bölgeyi yeniden okuyun.",
               "Last observed screen region of the group. Read the current region again during the test."),
    "provider_bounds": ("Sağlayıcının bildirdiği konum ve boyut. Gözlenen sınırlarla karşılaştırılabilir.",
                        "Position and size reported by the provider. Compare with the observed bounds."),
    "ancestor_names": ("Üst kapsayıcıların adları. Seçicinin hiyerarşik kapsamını açıklar.",
                       "Names of parent containers. They describe the locator's hierarchical scope."),
    "ancestors": ("Gözlem anında erişilebilirlik ağacında bulunan üst nesneler.",
                  "Parent objects in the accessibility tree at capture time."),
    "child_count": ("Sağlayıcının bildirdiği doğrudan alt öğe sayısı.",
                    "Number of immediate child elements reported by the provider."),
    "focused": ("Gözlem sırasında nesnede odak olup olmadığını bildirir.",
                "Shows whether the object had focus at capture time."),
    "class": ("Sağlayıcının bildirdiği denetim sınıfı. Nesnenin uygulamasını ayırt etmeye yarar.",
              "Control class reported by the provider. It helps identify the implementation."),
    "value": ("Gözlemlenen alan değeri. Metin, sayı veya sağlayıcıya özgü veri olabilir.",
              "Observed field value. It can be text, a number or provider-specific data."),
    "enabled": ("Nesnenin gözlem sırasında etkin olup olmadığı.", "Whether the object was enabled at capture time."),
    "visible": ("Sağlayıcının bildirdiği görünürlük. Gözlem kapsamını değerlendirmeye yarar.",
                "Visibility reported by the provider. Use it to assess observation coverage."),
    "read_only": ("Sağlayıcının alanı salt okunur olarak bildirip bildirmediği.",
                  "Whether the provider reports the field as read-only."),
    "selected": ("Bir seçim öğesinin veya onay kutusunun gözlemlenen durumu.",
                 "Observed state of a selectable element or checkbox."),
    "selection": ("Liste veya açılır listede gözlemlenen seçili seçenekler.",
                  "Observed selected options in a list or combo box."),
    "control_variant": ("Açılır listenin kaydırılabilir türü, örnek tarafından doğrulanabildiğinde bildirilir.",
                        "Scrollable combo box variant when verified by the sample."),
    "options": ("Sağlayıcıdan okunan liste seçenekleri. Kapsam bilgisi ayrı alandadır.",
                "List options read from the provider. Coverage is recorded separately."),
    "visible_options": ("Tarama sırasında görünür listede gözlemlenen seçenekler.",
                        "Options observed in the visible list at capture time."),
    "ambiguous_options": ("Aynı adla birden fazla kez gözlemlenen seçenek etiketleri.",
                          "Option labels observed more than once under the same name."),
    "options_coverage": ("Okunan seçeneklerin tüm listeyi kapsayıp kapsamadığı.",
                         "Whether the captured options cover the full list."),
    "cells": ("Okunabilen tablo hücreleri, kaynak satır ve sütun konumlarıyla birlikte.",
              "Readable table cells with their source row and column positions."),
    "headers": ("Tabloda okunan sütun başlıkları.", "Column headings captured from the table."),
    "rows": ("Tabloda bildirilen satır sayısı.", "Number of rows reported for the table."),
    "columns": ("Tabloda bildirilen sütun sayısı.", "Number of columns reported for the table."),
    "foreground": ("Okunabilen yazı veya ön plan renk kodu.", "Readable text or foreground color code."),
    "background": ("Okunabilen arka plan renk kodu.", "Readable background color code."),
    "border": ("Okunabilen kenarlık renk kodu.", "Readable border color code."),
    "foreground_family": ("Ön plan renginin yaklaşık renk ailesi.", "Approximate foreground color family."),
    "background_family": ("Arka plan renginin yaklaşık renk ailesi.", "Approximate background color family."),
    "rendered_colors": ("Örnek çizim yüzeyinden ölçülen piksel renkleri.",
                        "Pixel colors sampled from the rendered sample canvas."),
    "caption": ("Nesneyle ilişkilendirilen etiket. Alanın ne anlama geldiğini açıklamaya yarar.",
                "Label associated with the object. It helps explain the field's purpose."),
    "caption_method": ("Etiket ile denetim arasındaki ilişkinin nasıl bulunduğu.",
                       "How the relationship between the label and the control was established."),
    "caption_tooltip": ("İlişkili etiketin örnek uygulamadan okunan ipucu.",
                        "Tooltip read from the associated label in the sample application."),
    "tooltip": ("Nesnenin ipucu. Girdi biçimi veya izin verilen değerler burada açıklanabilir.",
                "Control tooltip. It may describe the input format or allowed values."),
    "option_aliases": ("Özgün açılır liste seçeneklerini benzersiz Python adlarıyla eşler.",
                       "Maps original combo-box choices to unique Python names."),
    "apply_confirmation": ("Düzenlenen değerin örnek tarafından uygulandığına dair gözlem durumu.",
                           "Observed confirmation that the sample applied an edited value."),
    "applied_value": ("Örneğin uyguladığını ayrı bir kaynaktan doğruladığı son değer.",
                      "Last value the sample independently confirmed was applied."),
    "shapes": ("Çizim alanında ayrı erişilebilir şekillerin bulunup bulunmadığını gösterir.",
              "Indicates whether individual shapes are exposed as accessible elements."),
    "tab_order": ("Gözlemdeki sekme sırası. Liste sunumunu düzenler.", "Observed tab order used to arrange listings."),
    "layout_order": ("Gözlemdeki göreli ekran sırası. Nesneleri sıralamak için kullanılır.",
                     "Relative screen order at capture time. It is used to order objects."),
    "automationid": ("UI Automation sağlayıcısının bildirdiği otomasyon kimliği. Kapsamda tekilliği kontrol edilmelidir.",
                     "Automation identifier reported by UI Automation. Verify uniqueness within the scope."),
    "boundingrectangle": ("Sağlayıcının bildirdiği ekran sınırları.", "Screen bounds reported by the provider."),
    "controltype": ("Sağlayıcının bildirdiği denetim türü.", "Provider-reported control type."),
    "isoffscreen": ("Sağlayıcının denetimi ekranda görünmüyor olarak işaretleyip işaretlemediği.",
                    "Whether the provider marks the control as off-screen."),
    "name": ("Sağlayıcının bildirdiği erişilebilir ad. Ekrandaki metinden farklı olabilir.",
             "Provider-reported accessible name. It may differ from screen text."),
    "labeledby": ("Sağlayıcının bildirdiği ilişkili etiket başvurusu.",
                  "Provider-reported reference to the associated label."),
    "processid": ("Gözlem anındaki sağlayıcı süreç kimliği. Oturum teşhisinde kullanılır.",
                  "Provider process ID at capture time. It is used for session diagnostics."),
    "nativewindowhandle": ("Gözlem anındaki geçici yerel pencere tutamacı.",
                           "Temporary native window handle at capture time."),
}


def export_field_text(path):
    raw = path[-1]
    native = "provider_properties" in path[:-1]
    token = raw.rsplit(".", 1)[-1] if native else raw
    if native and token.endswith("Property"):
        token = token[:-len("Property")]
    name = token if native else translate(EXPORT_FIELD_NAMES.get(raw, FIELDS.get(raw, raw)))
    lookup = {"isreadonly": "read_only", "isenabled": "enabled", "isselected": "selected",
              "runtimeid": "runtime_id", "classname": "class", "haskeyboardfocus": "focused"}
    key = lookup.get(token.lower(), token.lower()) if native else raw
    tips = EXPORT_FIELD_TIPS.get(key)
    if tips:
        return name, tips[int(language() == "en")]
    if native and token.startswith("Is") and token.endswith("PatternAvailable"):
        pattern = token[2:-len("PatternAvailable")]
        return name, translate("Sağlayıcının {} işlem örüntüsünü sunup sunmadığını bildirir.").format(pattern)
    if native:
        return name, translate("Sağlayıcının bildirdiği ham {} alanı. İçerik ve destek sağlayıcıya bağlıdır.").format(raw)
    if path[0] == "scope_names":
        return name, translate("Pencere veya sekme için katalogda kullanılan özel görünen ad.")
    return name, translate("Kayda eklenen {} alanı. Anahtar yolu, verinin kayıttaki yerini gösterir.").format(raw)


def error_text(message):
    lines = []
    for line in message.splitlines():
        if line in ERRORS:
            lines.append(line if language() == "en" else ERRORS[line])
            continue
        name, separator, issue = line.rpartition(" · ")
        if separator and issue in ALIAS_ERRORS:
            lines.append("{} · {}".format(name, translate(ALIAS_ERRORS[issue])))
            continue
        aliases = re.fullmatch(r"(\d+) aliases collide", issue)
        if separator and aliases:
            lines.append(translate("{} · bu Python adını {} kayıt kullanıyor").format(name, aliases[1]))
            continue
        changed = re.fullmatch(r"File changed since preview: (.*)", line)
        options = re.fullmatch(r"Multiple observed options share the label '(.*)'\.", line)
        if changed:
            lines.append(translate("Dosya önizlemeden sonra değişti. Yeniden önizleyin. · ") + changed[1])
        elif options:
            lines.append(translate("Birden fazla seçenek aynı etiketi taşıyor. · ") + options[1])
        else:
            lines.append(translate(line))
    return "\n".join(lines)


HELP = """
<h2>Object Studio kullanım rehberi</h2>
<p>Solda bulduğunuz nesneler, sağda seçili nesnenin ayrıntıları yer alır. Katalog,
bulduğunuz nesnelerin etiketlerini, konumlarını ve okunabilen verilerini saklar.</p>

<h3>1. İlk nesnenizi bulun</h3>
<p>Qt örneğini proje dizininden başlatın. Windows’ta <code>open-qt.bat</code>, Linux’ta
<code>bash open-qt.sh</code> komutunu kullanın. Açılan örneği <b>Hedef pencere</b> listesinden
seçin. Pencere adının bir bölümünü yazarak arayabilirsiniz. Linux X11’de liste, açılan ve
kapanan pencerelerle güncellenir. Kayıtlı örnek dışındaki pencerelerde sağlayıcı uyarısı
gösterilir. Yanındaki ok düğmesi desteklenen örneği öne getirir.</p>
<p><b>Tıklayarak Seç</b>’e (Ctrl+1), ardından örneğin <b>General</b>
sekmesindeki <b>Name</b> metin kutusuna tıklayın. Nesne ilk kez bulunuyorsa kataloğa
eklenir, kaydı zaten varsa doğrudan seçilir. <b>Göster</b> düğmesi açık Qt
penceresinde ilgili sekmeyi açar ve doğrulanan nesneyi sarı çerçeveyle işaretler.
Pencerenin tamamını işaretlemek için ağaçta pencerenin adını seçip <b>Göster</b>’e basın.
Vurgu süresini dişli simgesindeki <b>Ayarlar</b>’dan
değiştirebilirsiniz.</p>

<h3>2. Bir pencereyi keşfedin</h3>
<p><b>Canlı Tarama</b>’yı (Ctrl+2) başlatın ve <b>Lists</b>, <b>Advanced</b> gibi
sekme ve iç sekmeleri açın. Tarama, örneğin açık ikincil pencerelerini de izler.
Qt’de <b>General</b> sekmesindeki <b>Open Secondary Window</b> ile bunu deneyin.
Alt çubuk, bu taramada görünür olarak gözlenen farklı nesneleri sayar. İşiniz bitince
<b>Taramayı Durdur</b>’a (Ctrl+2) basın. Bazı nesneler sekme ilk açıldığında oluşur.</p>
<p>JavaFX örneğini Windows’ta <code>open-javafx.bat</code>, Linux’ta <code>bash open-javafx.sh</code>
ile başlatın. <b>Hedef pencere</b> listesinden seçin ve <b>Canlı Tarama</b>’yı başlatın.
Örnek, kayıtlı nesnelerin yanı sıra sahne ağacında bulduğu standart denetimleri de bildirir.
Örneğin <b>Temperature</b> sekmesindeki <b>Temperature progress</b> değerini <b>Oku</b> ile yenileyebilirsiniz.
<b>Göster</b> desteklenen kayıtlı nesnelerde ilgili sekmeyi açıp sarı çerçeve çizer.</p>

<h3>3. Kaydı inceleyin ve adlandırın</h3>
<p>Aramada etiket, değer, Python adı veya pencere ve sekme adını kullanın. <b>Tüm türler</b>
menüsünden bir tür seçerek sonucu daraltın. Türler Python adlarıyla uyumlu olarak
<code>textbox</code>, <code>combobox</code>, <code>comboboxlist</code> ve <code>tab</code>
gibi teknik adlarla görünür. Tür seçicisinin yanındaki oklarla ağaçtaki tüm dalları
daraltın veya genişletin. Sol alttaki <b>Tablo Görünümü</b> ve
<b>Ağaç Görünümü</b> düğmesiyle düzeni değiştirin. Ayırıcı konumu her görünüm için saklanır. Ctrl ile ayrı
kayıtlar, Shift ile aralık seçebilirsiniz.</p>
<p><b>Etiket</b> örnekten okunan addır. <b>Seçici</b> nesneyi tekrar bulmak için pencere,
sekme, tür ve erişilebilirlik bilgilerini kullanır. <b>Python adı</b> ise katalogda
seçtiğiniz takma addır. F2 ile ad alanına geçin. Turuncu metin kaydedilmemiş değişikliği
gösterir. Onay simgesi veya Enter kaydeder, geri alma simgesi veya Esc taslağı bırakır.
Aynı adı başka kayıt kullanıyorsa alan kısa süre kırmızı olur ve nedenini gösterir.
Kopyalama simgesi kayıtlı adı alır. Pencere veya sekme adını değiştirmek için ağaçta
sağ tıklayıp <b>Yeniden Adlandır</b>’ı seçin.</p>
<p><b>Özellikler</b> sekmesinde değerleri ve kaynaklarını inceleyin. Örneğin bir
renk koduyla birlikte yaklaşık renk ailesi görünür. <b>Gizli</b> nesne o anda ekranda
görünmez. <b>Bilinmiyor</b> bir değerin doğrulanamadığını, <b>Desteklenmiyor</b> kaynağın
o bilgiyi sunmadığını gösterir.</p>

<h3>4. Okuyun, değiştirin ve sonucu doğrulayın</h3>
<p>Tarama bittikten sonra <b>Name</b> nesnesine dönün. Sağ üstteki <b>Yaz</b> ile
bir metin girip <b>Metni Uygula</b>’ya basın. <b>Oku</b> ile kutunun güncel değerini
nesne başlığının altında görün. <b>Apply</b> düğmesini seçip <b>Tıkla</b>’yı kullanın,
sonra <b>Status</b> alanını okuyun. <b>Applied:</b> ile başlayan sonuç örneğin
değeri uyguladığını doğrular. <b>Metni Uygula</b> kutudaki metni değiştirir, örnekteki
<b>Apply</b> düğmesi ise ayarı onaylar. Beklediğiniz bir sonucu sınamak için nesneyi
seçip <b>Kontrol</b>’e basın. Okunacak alanı ve beklenen değeri yazın. Süre varsayılan
olarak 2 saniyedir. Uygulanan değeri sınamak için <b>Doğrulanan son değer</b> alanını
seçin. Kontrol sürerken hedef örnekte değişiklik yapabilir veya Inspector’da başka
bir nesneyi inceleyebilirsiniz. Sonuç, eşleşen değeri veya süre dolduğunda beklenen
ve son okunan değerleri gösterir. <b>İptal Et</b> ya da yeni bir işlem beklemeyi sonlandırır.</p>
<p>Girdi alanında <b>Enter</b> değişikliği uygular. <b>Shift+Enter</b> yeni satır ekler.
Geçici uyarılar beş saniye sonra kaybolur. Ayrıntılar <b>İşlem Geçmişi</b>’nde kalır.</p>
<p>Sağ üstteki komutlar seçili nesneye göre değişir. Örneğin metin kutusunda <b>Sil</b>,
onay kutusunda <b>İşaretle</b> ve <b>Kaldır</b>, listede <b>Seç</b> kullanılabilir.
Bilinen sekme kapalıysa Inspector gereken sekmeyi açıp nesneyi tekrar doğrular.
Pasif veya birden fazla hedefle eşleşen kayıtlar değiştirilemez.
Bir işlem sırasında sorun olursa <b>İşlem Geçmişi</b>’ndeki uyarıyı inceleyin.</p>

<h3>5. Seçenekleri ve tablo hücrelerini bulun</h3>
<p><b>Seçenekler</b> sekmesi okunabilen liste öğelerini gösterir. Arama alanına bir
parça yazıp eşleşen öğeleri ve sayısını görün. Arama yalnızca bu bölümün görünümünü
filtreler. <b>Seç</b> komutunun açılır menüsünde aynı anda en fazla 10 seçenek görünür.
Diğerlerine fare tekerleği, kaydırma çubuğu veya yön tuşlarıyla ulaşın. Aramada
bulduğunuz öğeye çift tıklayın veya <b>Seçimi Uygula</b>’ya basın. <b>Kontrol</b>,
örnekteki güncel seçenekleri gösterir.</p>
<p><b>Tablo Verisi</b> sekmesinde sütun başlığına tıklamak Inspector’daki görünümü sıralar.
<b>Satır</b> ve <b>Sütun</b> alanlarına 1’den başlayan özgün kaynak numaralarını girip
<b>Git</b>’e basın. Hücre değerini veya tablo verisini CSV ve JSON olarak panoya
kopyalayabilirsiniz. <b>Kontrol</b> ile karşılaştıracağınız görünür sütunları
işaretleyin. Değerler aynı satırda eşleşmelidir. İç içe ağaç için <b>Advanced → Defaults</b>
içindeki <b>Deployment Tree</b> nesnesini seçin. Ayrıntılardaki <b>Ağaç</b> sekmesi tüm
dalları açık gösterir. Bir düğümü örnekte seçmek için çift tıklayın veya <b>Seç</b>’e
basın. <b>Dalı Aç</b> ve <b>Dalı Kapat</b> örnekteki ilgili dalı değiştirir.
Nesne ağacında <b>group</b> kaydını seçerek grubun ekran bölgesini okuyabilirsiniz.</p>

<h3>6. Kataloğu kaydedin ve yeniden açın</h3>
<p>Alt çubuktaki <b>uyarı sayısına</b> tıklayın. Tür seçerek sonuçları daraltın.
<b>Nesneye Git</b> ile ilgili kaydı açın. Ad çakışmasında yeni adı yazıp Enter’a basın.
Eksik etiket veya Python adı için <b>Ad Öner</b> nesnenin bağlamını kullanır.
Belirsiz seçicide pencere, sekme ve grup bilgisini inceleyin. Önizlemedeki uyarılar
yalnızca dışa aktaracağınız nesneleri gösterir. Düzeltmeden sonra önizlemeyi yenileyin.</p>
<p><b>Dışa Aktar</b> sayfasında kapsamı seçin. <b>Önizle</b> ile proje adını girin,
<b>Klasör Seç</b> ile dosya değişikliklerini inceleyin ve <b>Kaydet</b>’e basın.
Örneğin <b>deneme</b> projesi <tt>deneme_objects.sikuli/deneme_objects.py</tt>
dosyasını oluşturur. Her nesne kendi Python değişkenine atanır. Alanlar girintili satırlarda
yer alır. <b>Nesneye git…</b> ile önizlemede ilgili bölümü açın. Kayıttan sonra dosya yolu
ve <b>Kayıt Klasörünü Aç</b> düğmesi görünür. <b>Katalog Aç</b> (Ctrl+O) ile örnek pencereyi açmadan
bu dosyayı inceleyebilirsiniz.</p>
<p>Açtığınız JSON veya Object Studio Python kataloğundaki değişiklikleri aynı dosyaya yazmak için
<b>Kataloğu Kaydet</b> (Ctrl+S) düğmesini kullanın. Önceki sürüm aynı klasörde yedeklenir.</p>
<p>Belirli alanlara ihtiyacınız varsa <b>Alanları seç → Alanları Düzenle…</b> ile listeyi
açın. Alanları arayın, kutuları işaretleyin ve üzerine gelerek açıklamalarını okuyun.
<b>Temel alanlar</b> varsayılandır. Seçici, kimlik, değer, gözlem durumu ve okunan renkleri koruyan kısa bir
katalog hazırlar. Tam liste seçenekleri ve ham sağlayıcı alanları için <b>Tüm alanlar</b>’ı seçin.</p>

<h3>7. Değişikliği bir referansla karşılaştırın</h3>
<p><b>İşlem Geçmişi → Karşılaştırma</b> altında <b>Referans Al</b>’ı kullanın veya
önceden kaydedilmiş bir kataloğu <b>Referans Aç…</b> ile seçin. Örnekte değişiklik yapıp
yeni durumu tarayın. <b>Karşılaştır</b>’a basınca önceki ve sonraki değerleri görebilirsiniz.
Qt <b>Graphics</b> sekmesindeki <b>Geometry canvas</b>, dört renk örneğini çizimin
kendisinden bildirir. Daire rengini değiştirip farkı incelemek için çizim alanına tıklayın.</p>

<h3>Okuma ve değiştirme nasıl çalışır?</h3>
<p>Qt nesneleri Windows’ta UI Automation, Linux’ta AT-SPI üzerinden okunur.
Linux’ta Java ATK Wrapper hazırsa <code>bash open-awt.sh</code> ve
<code>bash open-swing.sh</code> ile AWT ve Swing örneklerini açıp nesnelerini okuyabilirsiniz.
JavaFX örneğinin yerel modeli ayrı bir kaynak olarak gösterilir. Linux’ta sınanan
JavaFX sürümleri AT-SPI üzerinden yalnızca pencereyi yayımladı.</p>
<p><b>Oku</b> güncel bir tarama yapar. Değiştirme işlemlerinde Object Studio önce
tek bir hedefi doğrular, sonra isteği örneğe ait geçici yerel oturum üzerinden iletir.
Qt veya JavaFX örneği kendi nesnesini değiştirir. Object Studio ardından açık örnek
pencerelerini yeniden okuyarak sonuçları günceller. Uygun bağımlılıklar hazırlandığında
bu akış ağsız makinede çalışır. Canlı okuma ve değiştirme proje başlatıcılarının kaydettiği
sentetik örneklerle çalışır.</p>

<h3>Klavye kısayolları</h3>
<p><b>Ctrl+1</b> Tıklayarak seç &nbsp; · &nbsp; <b>Ctrl+2</b> Canlı taramayı başlat veya durdur<br>
<b>Ctrl+F</b> Aramaya geç &nbsp; · &nbsp; <b>Ctrl+O</b> Katalog aç &nbsp; · &nbsp;
<b>Ctrl+E</b> Dışa aktarmayı önizle<br>
<b>F2</b> Seçili nesnenin Python adını düzenle &nbsp; · &nbsp; <b>Enter</b> Adı kaydet<br>
<b>Esc</b> Ad taslağını, bekleyen seçimi veya taramayı iptal et &nbsp; · &nbsp; <b>F1</b> Yardımı aç</p>
"""

HELP_EN = """
<h2>Object Studio user guide</h2>
<p>The left panel lists the objects you have found. The right panel shows the selected
object's data, available actions and locator. Change the interface language from the
gear icon in the title bar.</p>
<h3>1. Find your first object</h3>
<p>Start the Qt sample from the project directory with <code>open-qt.bat</code> on Windows
or <code>bash open-qt.sh</code> on Linux. Select it from the <b>Target window</b> list or type part of
its name. On Linux X11, the list updates as windows open or close. Windows outside the
registered fixtures display a provider warning. The adjacent arrow brings a supported sample forward.</p>
<p>Choose <b>Pick Element</b> (Ctrl+1), then click <b>Name</b> on the sample's <b>General</b> tab.
The catalog adds it or selects its existing record. In an open Qt sample,
<b>Highlight</b> opens the corresponding tab and outlines the verified match.
Select the window in the tree and click <b>Highlight</b> to outline the entire window.
You can change the highlight duration in Settings.</p>
<h3>2. Explore sample windows</h3>
<p>Start <b>Live Capture</b> (Ctrl+2) and browse <b>Lists</b>, <b>Advanced</b>
and their nested tabs. Capture also watches the sample’s open secondary windows.
To try this in Qt, use <b>Open Secondary Window</b> on <b>General</b>. The footer counts distinct objects
observed while visible during this capture. Click <b>Stop Capture</b> or press Ctrl+2 when done.</p>
<p>Start JavaFX with <code>open-javafx.bat</code> on Windows or <code>bash open-javafx.sh</code>
on Linux. Select it from <b>Target window</b> and choose <b>Live Capture</b>.
The sample also reports standard controls discovered in its scene graph. For example, use
<b>Read</b> to refresh <b>Temperature progress</b> on the <b>Temperature</b> tab.
<b>Highlight</b> opens the relevant tab and outlines supported registered objects.</p>
<h3>3. Inspect and name a record</h3>
<p>Search by label, value, Python name or scope. Use <b>All types</b> to narrow results
by technical type, such as <code>textbox</code>, <code>combobox</code>, <code>comboboxlist</code>
or <code>tab</code>. Use the adjacent arrows to collapse or expand every branch. Choose
<b>Table View</b> or <b>Tree View</b> in the lower-left panel to switch layouts. Drag the
divider to resize either panel. Hold Ctrl or Shift to select multiple objects.</p>
<p>The <b>label</b> comes from the sample. The <b>locator</b> identifies the object in
its observed scope. The <b>Python name</b> is its catalog alias. Press F2 to edit, Enter
to save or Esc to discard a draft. Orange text marks a draft and a brief red highlight
explains an invalid or duplicate name. Use the copy icon to copy the saved name. Right-click
a window or tab in the tree to rename it in the catalog.</p>
<p>Open <b>Properties</b> to inspect values, approximate color families and their sources.
<b>Hidden</b> means the object is currently out of view. <b>Unknown</b> means the data
could not be verified. <b>Unsupported</b> means the provider does not expose the data.</p>
<h3>4. Read, change and verify</h3>
<p>After capture stops, choose <b>Name</b>. Use <b>Write</b> and <b>Apply Text</b>, then
<b>Read</b> to confirm the current edit. Select the sample's separate <b>Apply</b> button
and use <b>Click</b>. Read <b>Status</b> and check that its value starts with <b>Applied:</b>
and includes your text. Use <b>Check</b> on an object and enter the property, expected
value and timeout. The default timeout is two seconds. Choose <b>Last confirmed value</b>
to check what the sample committed. While the check runs, you can edit the sample or
browse other objects. The result shows the matching value or, at timeout, the expected
and last read values. Cancel or start another action to stop waiting.
Open <b>Activity</b> to investigate warnings.</p>
<p>Press <b>Enter</b> to submit an edit and <b>Shift+Enter</b> to insert a line break.
Temporary warnings clear after five seconds. The Activity tab keeps the details.</p>
<h3>5. Inspect options and table cells</h3>
<p>Search captured values in <b>Options</b>. To change the sample's selection, use the
<b>Apply Selection</b> button or double-click a search result. The selector shows up to ten
rows. <b>Check</b> refreshes the available options. In <b>Table Data</b>, click a column heading to sort locally or
enter the original one-based row and column and click <b>Go</b>. Copy individual cells or
the displayed table as CSV or JSON. To verify a row, choose visible columns and enter the expected
values. All values must match the same row. Select <b>Deployment Tree</b> under
<b>Advanced → Defaults</b> to see all branches in the Inspector's <b>Tree</b> tab.
Double-click a node or use <b>Select</b> to select it in the sample. The branch actions
expand or collapse that branch in the sample. Select a <b>group</b> record in the
object tree to read its screen region.</p>
<h3>6. Export and reopen a catalog</h3>
<p>Click the <b>warning count</b> at the bottom and filter by warning type.
Use <b>Go to Object</b> to inspect a record. For duplicate names, type a new name and press Enter.
Use <b>Suggest Name</b> to fill a missing label or Python name from the object's context.
For ambiguous locators, compare windows, tabs and groups. Preview warnings list only objects
included in the export. Refresh the preview after editing.</p>
<p>In <b>Export</b>, choose the scope, preview the data, review the destination and save.
A project named <b>sample</b> produces <tt>sample_objects.sikuli/sample_objects.py</tt>.
Each object is assigned to a Python variable with indented fields. Choose <b>Go to object…</b>
to jump to its block in the preview. After saving, the file path and <b>Open Saved Folder</b> appear.
Use <b>Open Catalog</b> (Ctrl+O) to inspect the file offline.</p>
<p>Use <b>Save Catalog</b> (Ctrl+S) to write changes to the opened JSON or Object Studio
Python catalog. The previous version is backed up in the same directory.</p>
<p>For a smaller data module, choose <b>Select fields → Edit Fields…</b> and mark the
fields you need. Search by name or key path and hover over a field to read its purpose.
<b>Core fields</b> is the default. It preserves the locator, identity, current value, observation
status and observed colors in a compact catalog. Use <b>All fields</b> for complete option lists and native provider data.</p>
<h3>7. Compare against a reference</h3>
<p>Open <b>Activity → Comparison</b> and choose <b>Take Reference</b> or open a previously
saved catalog with <b>Open Reference…</b>. Change the sample, capture its new state and
click <b>Compare</b> to review the previous and current values. The Qt sample's
<b>Geometry canvas</b> under <b>Graphics</b> reports four sampled colors from its rendered
surface. Click the canvas to change the circle color and compare the new observation.</p>
<h3>How reads and changes work</h3>
<p>Qt uses UI Automation on Windows and AT-SPI on Linux. With Java ATK Wrapper configured
on Linux, use <code>bash open-awt.sh</code> and <code>bash open-swing.sh</code> to inspect the AWT
and Swing samples. The JavaFX model is identified as a separate source. The JavaFX versions
tested on Linux published only the window over AT-SPI. <b>Read</b> refreshes the observation.
For changes, Object Studio first
verifies a unique target, then sends a local request to the launched sample.
The sample applies the change and Object Studio reads the current state again. This works
offline with the required dependencies. Live reads and changes work with synthetic samples registered by the project launchers.</p>
<h3>Keyboard shortcuts</h3>
<p><b>Ctrl+1</b> Pick element &nbsp; · &nbsp; <b>Ctrl+2</b> Start or stop live capture<br>
<b>Ctrl+F</b> Search &nbsp; · &nbsp; <b>Ctrl+O</b> Open catalog &nbsp; · &nbsp; <b>Ctrl+E</b> Preview export<br>
<b>F2</b> Edit Python name &nbsp; · &nbsp; <b>Enter</b> Save name<br>
<b>Esc</b> Discard the name draft or cancel a pending pick/capture &nbsp; · &nbsp; <b>F1</b> Open help</p>
"""


def naming_guide():
    examples = (
        ("tabitem", "", "Appearance"), ("tabitem", "Advanced", "Profiles"),
        ("label", "Appearance", "Foreground sample"), ("textbox", "General", "Name"),
        ("button", "General", "Apply"), ("checkbox", "General", "Enabled"),
        ("radio", "General", "Extended"), ("toggle", "General", "Toggle"),
        ("combobox", "Appearance", "Theme"), ("comboboxlist", "Lists", "Inventory Option"),
        ("list", "Lists", "Inventory List"), ("table", "Lists", "Inventory Table"),
        ("slider", "Appearance", "Preview scale"), ("spinbox", "Appearance", "Font Size"),
        ("date", "Appearance", "Delivery Date"), ("canvas", "Graphics", "Geometry canvas"),
    )
    window = observed(dict(window="Settings Window", label="Settings Window · Qt", role="window"), "qt", "example")
    inventory = observed(dict(window="Settings Window", tab="Lists", label="Inventory Option", role="combobox",
                              properties={"control_variant": property_value("comboboxlist", "supported"),
                                          "options": property_value(["Örnek 04 · Long multi word inventory option"], "supported")}),
                         "qt", "example")
    entries = [(translate("Pencere"), window["alias"])]
    entries.extend((translate(ROLES[role]), suggestion("qt Settings Window", tab, "", role, name))
                   for role, tab, name in examples)
    entries.extend((translate("Açılır liste öğesi"), name) for name in option_names(inventory).values())
    lines = "".join("<li>{} · <tt>{}</tt></li>".format(escape(title), escape(name)) for title, name in entries)
    if language() == "en":
        intro = ("<h3>Window details and Python names</h3>"
                 "<p>Select a window at the top of the tree to see its title, last position, size, sample identity and "
                 "available process and native window IDs. The latter IDs apply to the current session. "
                 "Rename a window or tab from its details to update its scope and generated names. Custom aliases are preserved.</p>"
                 "<p>The window's Python name is the prefix for every generated name in that window. Tab, group and label add scope. An associated label or a stable identifier "
                 "can supply the name. Current values and snapshot coordinates stay separate.</p>"
                 "<p>A control with a reported measurement relationship gets a <code>_unit_button</code> name, "
                 "such as <code>javafx_settings_window_temperature_temperature_unit_button</code>. "
                 "The recorded type continues to describe the control, for example <code>combobox</code>.</p>"
                 "<p>In Validation, enter a value from 10 to 100. Red marks invalid input, green a valid draft and "
                 "the normal theme color a value accepted by Apply.</p>")
    else:
        intro = ("<h3>Pencere ayrıntıları ve Python adları</h3>"
                 "<p>Ağaçtaki pencereyi seçerek başlığını, son konumunu, boyutunu, örnek kimliğini ve biliniyorsa "
                 "süreç ve yerel pencere kimliklerini görün. Süreç ve pencere kimlikleri oturuma özeldir. "
                 "Pencere veya sekmeyi ayrıntılardan yeniden adlandırınca kapsam ve otomatik adlar güncellenir. "
                 "El ile verilen özel Python adları korunur.</p>"
                 "<p>Pencerenin Python adı, o penceredeki tüm otomatik adların başına gelir. Sekme, grup ve etiket kapsamı tamamlar. İlişkili etiket veya "
                 "sağlayıcının sabit kimliği de adlandırmaya yardımcı olur. Güncel değer ve anlık koordinatlar ayrı kalır.</p>"
                 "<p>Bir ölçümle ilişkisi bildirilen birim seçicinin adı <code>_unit_button</code> ile biter. "
                 "Örnek ad <code>javafx_settings_window_temperature_temperature_unit_button</code>. "
                 "Kayıttaki tür, örneğin <code>combobox</code>, denetimin davranışını göstermeye devam eder.</p>"
                 "<p>Validation alanına 10 ile 100 arasında bir değer girin. Kırmızı geçersiz girdiyi, "
                 "yeşil geçerli taslağı ve normal tema rengi Apply ile kabul edilen değeri gösterir.</p>")
    return intro + "<ul>" + lines + "</ul>"


def help_html():
    return (HELP_EN if language() == "en" else HELP) + naming_guide()
