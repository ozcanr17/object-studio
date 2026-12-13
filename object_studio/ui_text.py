"""Presentation labels, error messages and the two offline help pages."""

from html import escape
import re
import unicodedata

from .catalog import option_names, property_value, suggestion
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
CONFIDENCE = {"high": "Yüksek", "medium": "Orta", "low": "Düşük",
              "unknown": "Bilinmiyor", "ambiguous": "Belirsiz"}
EVIDENCE = {
    "collision": "Seçici birden fazla nesneyle eşleşti.",
    "absent": "Son gözlemde nesneye erişilemedi.",
    "identifier": "Kapsamda tekil teknik kimlik",
    "linked": "Sağlayıcının bağladığı tekil etiket",
    "layout": "Yerleşimden çıkarılan etiket",
    "context": "Tür ve konumuyla tekil ad",
    "no_snapshot": "Kayıtta eşleşme sayıları yok.",
    "weak": "Ayırt edici bir ad veya tekil kimlik bulunamadı.",
}


def evidence_text(assessment):
    return " · ".join(filter(None, (translate(EVIDENCE[assessment.reason]), assessment.evidence)))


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
    "AWT Choice": "Uygulama modeli · AWT Choice",
    "Local fixture model": "Uygulamanın yerel veri modeli",
    "Fixture launch settings": "Uygulamanın başlatma bilgileri",
    "Local fixture window API": "Pencerenin yerel API’si",
    "Accessible label": "Erişilebilir etiket",
    "JavaFX inventory preloader": "Laboratuvar · JavaFX Preloader",
    "JavaFX fixture model": "Sentetik · Uygulama modeli",
    "JavaFX scene graph": "Sentetik · Sahne ağacı",
    "real · Windows UI Automation": "Canlı · Windows UI Automation",
    "real · Windows Java Access Bridge": "Canlı · Windows Java Access Bridge",
    "real · Linux AT-SPI": "Canlı · Linux AT-SPI",
    "No accessible color value": "Erişilebilirlik kaynağı renk değeri sunmadı.",
    "Approximate sRGB color family": "Yaklaşık sRGB renk ailesi",
    "Rendered fixture canvas": "Çizim yüzeyinden okundu",
    "Painted shapes have no accessible nodes": "Çizilen şekiller ayrı nesne olarak okunamıyor.",
    "Accumulated accessibility observations": "Tarama sırasında gözlemlenen seçenekler",
    "Indeterminate toggle": "Anahtarın durumu belirsiz",
}
FIELDS = {
    "window_title": "Kaynak pencere başlığı", "window_x": "Sol konum (X)", "window_y": "Üst konum (Y)",
    "window_width": "Pencere genişliği", "window_height": "Pencere yüksekliği",
    "pid": "İşlem kimliği (PID)", "window_pid": "Pencere işlem kimliği", "window_id": "Yerel pencere kimliği",
    "application_id": "Uygulama kimliği", "app_version": "Uygulama sürümü", "root_directory": "Çalışma dizini",
    "accessible_children": "Doğrudan erişilebilir alt nesne sayısı",
    "display_text": "Ekrandaki yazı", "validation_state": "Girdi doğrulaması",
    "minimum": "En düşük değer", "maximum": "En yüksek değer",
    "label_source": "Adın kaynağı",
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
    "The control is no longer available. Open its tab and capture again.":
        "Nesne artık erişilebilir değil. İlgili sekmeyi açıp yeniden tarayın.",
    "The control is disabled.": "Nesne uygulamada devre dışı.",
    "The provider did not acknowledge the operation.":
        "Erişilebilirlik sağlayıcısı işlemi onaylamadı. Tekrarlamadan önce güncel değeri okuyun.",
    "The operation timed out. Read the current value before retrying.":
        "İşlem zaman aşımına uğradı. Tekrarlamadan önce güncel değeri okuyun.",
    "The accessibility provider denied access. Check the target's desktop and access level.":
        "Erişilebilirlik sağlayıcısı erişimi reddetti. Hedef masaüstünü ve erişim düzeyini kontrol edin.",
    "The provider did not expose the option as a selectable child.":
        "Sağlayıcı bu seçeneği seçilebilir olarak yayımlamadı. Hedefte listeyi açıp tekrar okuyun.",
    "More than one option has this name.": "Aynı adda birden çok seçenek var. Seçim uygulanmadı.",
    "The fixture process no longer owns this window.": "Pencere artık seçilen sürece ait değil. Hedefi yeniden seçin.",
    "Accessibility tree exceeded the scan limit.": "Erişilebilirlik ağacı tarama sınırını aştı. Daha dar bir pencere açıp yeniden deneyin.",
    "The current toggle state is indeterminate.": "Anahtarın durumu belirsiz. Önce hedefte durumu kontrol edin.",
    "Enter a number within the control's range.": "Nesnenin kabul ettiği aralıkta bir sayı girin.",
    "Java Access Bridge text is limited to 1023 UTF-16 units.":
        "Bu Java Access Bridge işleminde metin en çok 1023 UTF-16 birimi olabilir.",
    "No preloader data. Restart the inventory lab with --preloader.":
        "Preloader verisi yok. Laboratuvarı --preloader ile yeniden açın.",
    "Different account. Start Inspector in the window owner's desktop session.":
        "Pencere başka kullanıcıya ait. Inspector’ı o kullanıcının masaüstünde açın.",
    "Unverified application. Select a supported lab window.":
        "Uygulama doğrulanamadı. Desteklenen bir laboratuvar penceresi seçin.",
    "Cannot verify this process. Check that the window is still open.":
        "İşlem doğrulanamadı. Pencerenin hâlâ açık olduğunu kontrol edin.",
    "Cannot verify the window process. Use the same Windows desktop and access level.":
        "Pencere süreci doğrulanamadı. Aynı Windows masaüstünü ve erişim düzeyini kullanın.",
    "Cannot read the window process arguments.": "Pencere sürecinin başlatma bilgileri okunamadı.",
    "Windows Java Access Bridge did not expose this window. Check the target JVM's accessibility configuration.":
        "Java Access Bridge pencereyi sunmadı. Hedef JVM’nin erişilebilirlik ayarını kontrol edin.",
    "Multiple sessions match. Close duplicate windows and try again.":
        "Birden çok oturum eşleşti. Yinelenen pencereleri kapatıp tekrar deneyin.",
    "AT-SPI cannot see the window. Use the same desktop and accessibility session.":
        "AT-SPI pencereyi göremiyor. Aynı masaüstü ve erişilebilirlik oturumunu kullanın.",
    "Only the window is accessible. The application must expose its controls.":
        "Yalnız pencere okunabildi. Uygulamanın erişilebilirlik desteğini kontrol edin.",
    "AT-SPI exposed only the JavaFX window. Try the accessible JavaFX lab.":
        "AT-SPI yalnızca JavaFX penceresini yayımladı. Erişilebilir JavaFX laboratuvarını deneyin.",
    "The control changed. Select it again.": "Nesne değişti. Yeniden seçin.",
    "This field is read-only.": "Bu alan salt okunur.",
    "The application rejected the action.": "Uygulama işlemi reddetti.",
    "The change could not be confirmed by reading it back.": "Değişiklik tekrar okunarak doğrulanamadı.",
    "This action is not exposed by the application.": "Uygulama bu işlem için erişim sunmuyor.",
    "This host has no fixture accessibility adapter.": "Bu sistemde uygulamaları tarama desteği bulunamadı.",
    "Unavailable fixture for this host.": "Bu uygulama bu sistemde kullanılamıyor.",
    "Build the Swing fixture with playground/java/build first.":
        "Swing uygulamasını önce playground/java/build komut dosyasıyla hazırlayın.",
    "Java 11 is required for the Swing fixture.": "Swing uygulamasını açmak için Java 11 gerekiyor.",
    "Java 11 is required to launch the Java samples.": "Java uygulamalarını açmak için Java 11 gerekiyor.",
    "JAVA_HOME does not point to a Java runtime.": "JAVA_HOME geçerli bir Java çalışma ortamını göstermiyor.",
    "Set OBJECT_STUDIO_JAVAFX_LIB to the JavaFX SDK lib directory.":
        "OBJECT_STUDIO_JAVAFX_LIB değişkenini JavaFX SDK içindeki lib klasörüne ayarlayın.",
    "The JavaFX sample requires a JDK with javac.": "JavaFX uygulaması için javac içeren bir JDK gerekiyor.",
    "JavaFX runtime is missing. Open the platform archive or set OBJECT_STUDIO_RUNTIME_DIR.":
        "JavaFX çalışma ortamı eksik. Platform arşivini açın veya OBJECT_STUDIO_RUNTIME_DIR değişkenini ayarlayın.",
    "The selected fixture exited. Launch a new session.": "Uygulama kapandı. Uygulamayı yeniden açın.",
    "The accessibility backend returned no fixture components.": "Erişilebilir nesne bulunamadı.",
    "No accessible fixture element is present at this point.": "Tıklanan konumda erişilebilir nesne yok.",
    "Multiple accessible elements overlap this point. Scan the window to inspect them.":
        "Bu konumda birden fazla nesne var. Nesneleri ayırt etmek için pencereyi tarayın.",
    "The backend did not expose a fixture accessibility tree.": "Pencerenin nesneleri okunamadı.",
    "The JavaFX fixture did not publish its model.": "Veri modeli zamanında yayımlanmadı. Pencereyi yeniden açın.",
    "Fixture window is closed, unavailable or ambiguous.": "Seçilen pencere kapalı, erişilemiyor veya ayırt edilemiyor.",
    "Accessibility scan timed out.": "Tarama zaman aşımına uğradı. Yeniden deneyin.",
    "Accessibility scan failed.": "Pencere taranamadı.",
    "A Java accessibility node became unavailable during scan.": "Tarama sırasında bir Java nesnesine erişim kesildi.",
    "Java accessibility tree exceeded the scan limit.": "Java nesne ağacı tarama sınırını aştı.",
    "AT-SPI tree exceeded the scan limit.": "AT-SPI nesne ağacı tarama sınırını aştı.",
    "An AT-SPI node disappeared during scan. Scan again.": "Tarama sırasında bir nesne kayboldu. Yeniden tarayın.",
    "An AT-SPI child became unavailable.": "AT-SPI bir alt nesneyi okuyamadı.",
    "X11 pointer is unavailable.": "X11 işaretçisinin konumu okunamadı.",
    "The fixture process no longer owns this window.": "Pencere artık uygulamaya ait değil.",
    "Fixture PID did not match the window.": "Pencere uygulamanın işlemiyle eşleşmedi.",
    "BLOCKED · the 64-bit Java Access Bridge DLL is unavailable in the fixture JDK.":
        "Uygulamanın JDK’sında 64 bit Java Access Bridge DLL dosyası bulunamadı.",
    "BLOCKED · Windows Java Access Bridge did not register the harness Swing window.":
        "Java Access Bridge, Swing uygulamasının penceresini kaydetmedi.",
    "BLOCKED · PyAT-SPI is unavailable for the active Python interpreter.":
        "Kullanılan Python ortamında PyAT-SPI bulunamadı. bash setup-linux.sh --check ile denetleyin.",
    "BLOCKED · the AT-SPI desktop registry is unavailable.": "AT-SPI masaüstü kaydına erişilemiyor.",
    "BLOCKED · AT-SPI did not expose a unique harness fixture window.": "AT-SPI, pencereyi tekil olarak bulamadı.",
    "BLOCKED · fixture picking requires an X11 display.": "Tıklayarak seçim yapmak için X11 oturumu gerekiyor.",
    "BLOCKED · the X11 display could not be opened.": "X11 ekranına erişilemedi.",
    "Unsupported Object Studio catalog format.": "Bu dosya desteklenen bir Object Studio kataloğu değil.",
    "Catalog components must be a list.": "Katalogdaki nesneler bir liste olmalıdır.",
    "Invalid fixture component in catalog.": "Katalogda geçersiz bir nesne var.",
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
    "No preloader data. Restart the inventory lab with --preloader.":
        "Preloader verisi yok. Laboratuvarı --preloader ile yeniden açın.",
    "locator matches multiple elements": "seçici birden fazla nesneyle eşleşiyor",
    "enter a valid snake_case alias": "küçük harf, rakam ve alt çizgiyle geçerli bir Python adı yazın",
    "invalid option alias": "seçeneğin Python adı geçersiz",
}

EXPORT_FIELD_NAMES = {
    "alias": "Python adı", "label": "Etiket", "display_label": "Katalog etiketi",
    "fixture": "Uygulama", "description": "Katalog açıklaması", "window": "Pencere",
    "tab": "Sekme", "panel": "Grup", "role": "Tür", "source": "Kaynak", "observed_at": "Gözlem zamanı",
    "ambiguous": "Eşleşme belirsizliği", "identity_candidates": "Kimlik adayları",
    "accessible_name": "Erişilebilir ad", "ancestor_names": "Üst öğelerin adları", "fixture_key": "Uygulama anahtarı",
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
    "window_title": ("Pencerenin özgün başlığı. Katalogda görünen ad ayrı saklanır.",
                     "Original fixture window title. The catalog display name is stored separately."),
    "window_x": ("Son gözlenen pencerenin sol ekran konumu.", "Last observed left screen coordinate."),
    "window_y": ("Son gözlenen pencerenin üst ekran konumu.", "Last observed top screen coordinate."),
    "window_width": ("Son gözlenen pencere genişliği.", "Last observed window width."),
    "window_height": ("Son gözlenen pencere yüksekliği.", "Last observed window height."),
    "accessible_children": ("Sağlayıcının doğrudan pencere altında bildirdiği alt nesne sayısı.",
                            "Number of immediate children reported by the window's accessibility provider."),
    "application_id": ("Kayıtlı sentetik uygulamanın sabit kimliği.", "Stable identity of the application."),
    "pid": ("Başlatıcının doğruladığı süreç kimliği. Oturum boyunca geçerlidir.",
            "Process ID verified for this window. Valid for the current session."),
    "window_pid": ("Pencere sağlayıcısının bildirdiği sahip süreç kimliği. Oturuma göre değişebilir.",
                   "Owner process ID reported by the window provider. May change between sessions."),
    "window_id": ("Pencere sağlayıcısının bildirdiği anlık kimlik. Linux’ta X11 XID, Windows’ta pencere tanıtıcısı olabilir.",
                  "Transient window identifier reported by the provider, such as an X11 XID or Windows window handle."),
    "app_version": ("Sentetik uygulamanın bildirdiği uygulama sürümü.", "Application version reported by the fixture."),
    "root_directory": ("Uygulamanın başlatıldığı yerel çalışma dizini.",
                       "Local working directory used to launch the fixture."),
    "alias": ("Kodda nesneyi adlandırır. Erişilebilirlik seçicisinden ayrıdır.",
              "Names the object in code. It is separate from the accessibility locator."),
    "label": ("Kaynağın bildirdiği özgün etiket. Nesneyi okuyarak tanımaya yarar.",
              "Original label supplied by the source. Use it to recognize the object."),
    "display_label": ("Katalogda gösterilen etiket. Eski kataloglardan gelebilir.",
                      "Display label carried by some older catalogs."),
    "description": ("Katalogda eklenen kullanıcı notu.", "User-authored note in the catalog."),
    "fixture": ("Nesnenin geldiği uygulama ve araç takımı. Aynı ada sahip kayıtları ayırmaya yardım eder.",
                "Identifies the application and toolkit. It helps distinguish records with the same name."),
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
    "fixture_key": ("Sentetik uygulamanın bildirdiği teknik anahtar. Tekil eşleşme kontrolüne yardımcı olur.",
                    "Technical key published by the application. It helps verify a unique match."),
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
    "control_variant": ("Açılır listenin kaydırılabilir türü, uygulama tarafından doğrulanabildiğinde bildirilir.",
                        "Scrollable combo box variant when verified by the application."),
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
    "rendered_colors": ("Çizim yüzeyinden ölçülen piksel renkleri.",
                        "Pixel colors sampled from the rendered canvas."),
    "caption": ("Nesneyle ilişkilendirilen etiket. Alanın ne anlama geldiğini açıklamaya yarar.",
                "Label associated with the object. It helps explain the field's purpose."),
    "caption_method": ("Etiket ile denetim arasındaki ilişkinin nasıl bulunduğu.",
                       "How the relationship between the label and the control was established."),
    "label_source": ("Adın etiketten, erişilebilir addan, ipucundan, kimlikten veya sınıftan geldiğini gösterir.",
                     "Shows whether the name came from a label, accessible text, a prompt, an ID or a class."),
    "caption_tooltip": ("İlişkili etiketin uygulamadan okunan ipucu.",
                        "Tooltip read from the associated label in the application."),
    "tooltip": ("Nesnenin ipucu. Girdi biçimi veya izin verilen değerler burada açıklanabilir.",
                "Control tooltip. It may describe the input format or allowed values."),
    "option_aliases": ("Özgün açılır liste seçeneklerini benzersiz Python adlarıyla eşler.",
                       "Maps original combo-box choices to unique Python names."),
    "apply_confirmation": ("Düzenlenen değerin uygulama tarafından uygulandığına dair gözlem durumu.",
                           "Observed confirmation that the applied an edited value."),
    "applied_value": ("Uygulamanın uyguladığını ayrı bir kaynaktan doğruladığı son değer.",
                      "Last value the application independently confirmed was applied."),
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
            lines.append(line.replace("fixture", "application").replace("sample", "application") if language() == "en" else ERRORS[line])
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

<p><b>İlk kullanım</b> · Object Studio ile laboratuvarı ayrı ayrı açın. Paketteki
<tt>open-qt.bat</tt> veya <tt>bash open-qt.sh</tt> komutuyla bir pencere açabilirsiniz.
Bir alanı seçin, sağda değerini okuyun ve kaydı kataloğa aktarın.
Bir otomasyon yazıyorsanız <a href="#drafts">fonksiyon taslaklarına</a> veya
<a href="#example">örnek çağrıya</a> geçin.</p>
<h3>1. İlk nesnenizi bulun</h3>
<p>İnceleyeceğiniz laboratuvar penceresini görünür bırakın. <b>Tıklayarak Seç</b> (Ctrl+1)
ile başlayıp bir nesneye tıklayın. Yeni bir nesne kataloğa eklenir, kayıtlı bir nesne
doğrudan seçilir. Seçimi Esc ile iptal edebilirsiniz.</p>
<h3>2. Pencereyi tarayın</h3>
<p><b>Canlı Tarama</b> (Ctrl+2) düğmesine, ardından pencerenin içine tıklayın.
Üstte ana pencere adı, altta gözlenen nesne sayısı görünür. Sekmeleri ve bağlı pencereleri
açarak tarama kapsamını genişletin. Durdurmak için Ctrl+2 tuşlarına tekrar basın.</p>
<p>Projeye ait sentetik Qt, JavaFX, Swing ve AWT pencereleri doğrudan Python veya Java ile açılmışken de seçilebilir.
Tarama başlamazsa pencereyi ve Inspector’ı aynı kullanıcı ve grafik oturumunda açın.
Linux’ta AT-SPI için aynı erişilebilirlik oturumu gerekir. <b>JavaFX Preloader</b>
kaynağı, laboratuvar açılırken yüklenen ayrı yardımcıdan gelir. Önceden açılmış
pencereye sonradan eklenemez. Yalnız pencere okunuyorsa
uygulama iç denetimlerini yayımlamıyor olabilir. Desteklenen nesnelerde <b>Göster</b>
ilgili nesneyi vurgular. Ayarlar’dan vurgu süresini değiştirebilirsiniz.</p>

<h3>Tarama raporunu okuyun</h3>
<p>Canlı taramayı durdurup alttaki <b>Tarama Raporu</b> düğmesine basın.
Her turda gözlenen seçicilerin son kayıtları, pencere ve gizli nesneler dahil, burada yer alır.
Alttaki canlı sayaç yalnızca görünürlüğü doğrulanan seçicileri sayar.
Toplam okuma süresi tamamlanan turları kapsar. Turlar arasındaki bekleme bu süreye girmez.</p>
<p>Soldan bir filtre seçin. Aynı nesne birden fazla filtreye girebilir.
<b>Eksik veya genel etiket</b>, kaynağın ad vermediği ya da “Input 2” gibi bir ad verdiği
nesneleri gösterir. Object Studio, ilişkili etiketi veya aynı sekme ve grupta tekil bir
teknik kimliği Python adına katabilir. Ham adı <b>Özellikler → Kaynak etiketi</b> altında bulabilirsiniz.</p>
<p><b>Tanıma güveni</b> o taramadaki kanıtı özetler. Tekil teknik kimlik veya sağlayıcının
bağladığı tekil etiket yüksek, bağlamda tekil ad veya yerleşimden çıkarılan etiket orta güven sağlar.
Ayırt edici kanıt zayıfsa düşük, eşleşme verisi yoksa bilinmiyor görünür.
<b>Belirsiz</b> seçicide birden fazla nesne eşleşir. Tekil bir satırda <b>Nesneye Git</b>
ile dayanağı inceleyin. Nesnenin tekrar bulunduğunu yeni taramada doğrulayın.</p>
<h3>3. Kaydı inceleyin ve adlandırın</h3>
<p>Aramada etiket, değer, Python adı veya pencere ve sekme adını kullanın. <b>Tüm türler</b>
menüsünden bir tür seçerek sonucu daraltın. Türler Python adlarıyla uyumlu olarak
<code>textbox</code>, <code>combobox</code>, <code>comboboxlist</code> ve <code>tab</code>
gibi teknik adlarla görünür. Tür seçicisinin yanındaki oklarla ağaçtaki tüm dalları
daraltın veya genişletin. Sol alttaki <b>Tablo Görünümü</b> ve
<b>Ağaç Görünümü</b> düğmesiyle düzeni değiştirin. Ayırıcı konumu her görünüm için saklanır. Ctrl ile ayrı
kayıtlar, Shift ile aralık seçebilirsiniz.</p>
<p><b>Etiket</b> uygulamadan okunan addır. <b>Seçici</b> nesneyi tekrar bulmak için pencere,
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
sonra <b>Status</b> alanını okuyun. <b>Applied:</b> ile başlayan sonuç uygulamanın
değeri uyguladığını doğrular. <b>Metni Uygula</b> kutudaki metni değiştirir, hedefteki
<b>Apply</b> düğmesi ise ayarı onaylar. Beklediğiniz bir sonucu sınamak için nesneyi
seçip <b>Kontrol</b>’e basın. Okunacak alanı ve beklenen değeri yazın. Süre varsayılan
olarak 2 saniyedir. Uygulanan değeri sınamak için <b>Doğrulanan son değer</b> alanını
seçin. Kontrol sürerken hedefte değişiklik yapabilir veya Inspector’da başka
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
hedefteki güncel seçenekleri gösterir.</p>
<p><b>Tablo Verisi</b> sekmesinde sütun başlığına tıklamak Inspector’daki görünümü sıralar.
<b>Satır</b> ve <b>Sütun</b> alanlarına 1’den başlayan özgün kaynak numaralarını girip
<b>Git</b>’e basın. Hücre değerini veya tablo verisini CSV ve JSON olarak panoya
kopyalayabilirsiniz. <b>Kontrol</b> ile karşılaştıracağınız görünür sütunları
işaretleyin. Değerler aynı satırda eşleşmelidir. İç içe ağaç için <b>Advanced → Defaults</b>
içindeki <b>Deployment Tree</b> nesnesini seçin. Ayrıntılardaki <b>Ağaç</b> sekmesi tüm
dalları açık gösterir. Bir düğümü hedefte seçmek için çift tıklayın veya <b>Seç</b>’e
basın. <b>Dalı Aç</b> ve <b>Dalı Kapat</b> hedefteki ilgili dalı değiştirir.
Nesne ağacında <b>group</b> kaydını seçerek grubun ekran bölgesini okuyabilirsiniz.</p>

<h3>6. Kataloğu kaydedin ve yeniden açın</h3>
<p>Alt çubuktaki <b>uyarı sayısına</b> tıklayın. Tür seçerek sonuçları daraltın.
<b>Nesneye Git</b> ile ilgili kaydı açın. Ad çakışmasında yeni adı yazıp Enter’a basın.
Eksik etiket veya Python adı için <b>Ad Öner</b> nesnenin bağlamını kullanır.
Belirsiz seçicide pencere, sekme ve grup bilgisini inceleyin. Önizlemedeki uyarılar
yalnızca dışa aktaracağınız nesneleri gösterir. Düzeltmeden sonra önizlemeyi yenileyin.</p>
<p><b>Dışa Aktar</b> sayfasında kapsamı seçin. <b>Önizle</b> ile proje adını girin,
<b>Klasör Seç</b> ile dosya değişikliklerini inceleyin ve <b>Kaydet</b>’e basın.
Örneğin <b>deneme</b> projesi <tt>deneme_objects_lib.sikuli/deneme_objects_lib.py</tt>
dosyasını oluşturur. Her nesnenin sözlüğü kendi Python adına atanır. Alan seçimi değişken adını değiştirmez. Alanlar girintili satırlarda
yer alır. <b>Nesneye git…</b> ile önizlemede ilgili bölümü açın. Kayıttan sonra dosya yolu
ve <b>Kayıt Klasörünü Aç</b> düğmesi görünür. <b>Katalog Aç</b> (Ctrl+O) ile pencereyi açmadan
bu dosyayı inceleyebilirsiniz.</p>
<p>Açtığınız JSON veya Object Studio Python kataloğundaki değişiklikleri aynı dosyaya yazmak için
<b>Kataloğu Kaydet</b> (Ctrl+S) düğmesini kullanın. Önceki sürüm aynı klasörde yedeklenir.</p>
<p>Belirli alanlara ihtiyacınız varsa <b>Alanları seç → Alanları Düzenle…</b> ile listeyi
açın. Alanları arayın, kutuları işaretleyin ve üzerine gelerek açıklamalarını okuyun.
<b>Temel alanlar</b> varsayılandır. Seçici, kimlik, değer, gözlem durumu ve okunan renkleri koruyan kısa bir
katalog hazırlar. Tam liste seçenekleri ve ham sağlayıcı alanları için <b>Tüm alanlar</b>’ı seçin.</p>

<h3>7. Değişikliği bir referansla karşılaştırın</h3>
<p><b>İşlem Geçmişi → Karşılaştırma</b> altında <b>Referans Al</b>’ı kullanın veya
önceden kaydedilmiş bir kataloğu <b>Referans Aç…</b> ile seçin. Hedefte değişiklik yapıp
yeni durumu tarayın. <b>Karşılaştır</b>’a basınca önceki ve sonraki değerleri görebilirsiniz.
</p>
<h3><a name="drafts"></a>8. Fonksiyon taslağı hazırlayın</h3>
<p><b>Dışa Aktar → Test taslakları</b> bölümünde soldan ne üretmek istediğinizi seçin.
Sağda oluşan Python kodunu inceleyin. Taslak bir fonksiyon tanımıdır. Dosyayı açmak veya
içe aktarmak hedefte işlem başlatmaz. Test betiğiniz fonksiyonu çağırdığında çalışır.</p>
<p><b>Tek tür</b> · Örneğin soldan <tt>textbox</tt> seçin. Üstteki listede
<b>Genel taslak</b> seçiliyse <tt>check_textbox</tt> fonksiyonuna ikinci argüman olarak
tek bir nesne verirsiniz. Bu taslağı tarama yapmadan da hazırlayabilirsiniz.
Bir katalog değişkeni seçerseniz fonksiyon nesneyi kendisi bulur ve ikinci argüman
olarak katalog modülünü bekler. Tek uygun kayıt otomatik seçilebilir. Kopyalamadan önce
ilk satırda <tt>target</tt> mı, <tt>objects</tt> mi yazdığını kontrol edin.</p>
<p><b>Tüm taslaklar</b> · Her nesne türü için bir fonksiyonu
<tt>object_studio_templates.py</tt> dosyasında toplar. Türlerde yaptığınız değişken
seçimleri korunur. Bağlanmamış türler genel kalır.</p>
<p><b>Katalogdan test modülü</b> · Her uygun nesne için Python adını kullanan
bir kontrol üretir. Örneğin adı <tt>isim</tt> olan kayıt <tt>check_isim</tt>
fonksiyonunu oluşturur. Aynı türden beş farklı alanı ayrı ayrı kontrol etmek için
bu yolu kullanın. Hazır ve kapsam dışı sayılarını inceleyin. Geçersiz veya yinelenen
adı düzeltin, seçicinin tek bir nesneye karşılık geldiğini doğrulayın.</p>
<p><b>Kodu kopyala</b> ekrandaki bloğu panoya alır. <b>Dışa Aktar…</b> seçtiğiniz
klasöre yeni bir dosya yazar. Aynı adlı dosya varsa başka bir klasör seçin.
Katalog adlarını değiştirdiğinizde hem nesne dosyasını hem bağlı fonksiyonları yenileyin.</p>
<h3><a name="example"></a>9. İlk fonksiyonu çağırın</h3>
<p>Paket kökünü, <tt>examples</tt> ve <tt>examples/playground_objects_lib.sikuli</tt>
klasörlerini betiğinizin Python arama yoluna ekleyin. Oturumu
<tt>from object_studio.fixture_client import Fixture</tt> ve
<tt>with Fixture(paket_koku, "qt") as session:</tt> ile açın. Aşağıdaki satırları açık bir Qt
laboratuvar oturumunda, <tt>with Fixture(...) as session:</tt> bloğunun içinde kullanın.
İlk çağrı metni yazar ve okur. İkinci çağrı yalnızca beklenen değeri kontrol eder.</p>
<pre>import playground_objects_lib as objects
from object_studio_templates import check_textbox

field = objects.qt_settings_window_general_name_textbox
check_textbox(session, field, u"Demo", text=u"Demo", seconds=5)
check_textbox(session, field, u"Demo")</pre>
<p><tt>session</tt> açık oturumdur. <tt>field</tt> dışa aktarılan tek nesnedir.
<tt>u"Demo"</tt> beklenen metin, <tt>text</tt> yazılacak metin ve
<tt>seconds</tt> eşleşme için en uzun bekleme süresidir. Varsayılan süre 2 saniyedir.
<tt>clear=True</tt> önce alanı temizler. Yalnızca silmeyi sınarken beklenen değer olarak
<tt>u""</tt> verin. Katalogdaki eski değer değişmez. Güncel değeri <tt>session.get(field)</tt> ile okuyun.</p>
<p>Paketin <tt>examples/object_studio_catalog_checks.py</tt> dosyası
<b>Katalogdan test modülü</b> çıktısının çalışan bir örneğidir. Aynı alanı sınamak için yukarıdaki
<tt>objects</tt> içe aktarımını ve açık oturumu kullanın. Bu kez modülün tamamını geçirin.</p>
<pre>from object_studio_catalog_checks import check_qt_settings_window_general_name_textbox

check_qt_settings_window_general_name_textbox(session, objects, u"Demo")</pre>
<p><b>Hangi değeri vermeliyim?</b><br>
<b>Onay kutusu</b> · <tt>True</tt> işaretli, <tt>False</tt> işaretsiz demektir.
Durumu değiştirmek için <tt>change=True</tt> ekleyin.<br>
<b>Liste ve açılır liste</b> · Beklenen seçim <tt>[u"Books"]</tt> gibi bir listedir.
Seçim yoksa <tt>[]</tt> kullanın. Seçmek için <tt>choose=u"Books"</tt> verin.
Kaydırılabilir listede seçenek metni tam ve tekil olmalıdır.<br>
<b>Tablo</b> · <tt>expected_row={"ID": "3", "Quantity": "15"}</tt> iki hücreyi
aynı satırda arar. Başlıkları ve değerleri kendi tablonuzdan alın.<br>
<b>Ağaç</b> · Aynı adlı düğümleri ayırmak için seçeneklerdeki tam dal yolunu kullanın.<br>
<b>Kaydırıcı ve sayı alanı</b> · <tt>new_value</tt> yeni değeri ayarlar.
Sayı alanında tek adım için bunun yerine <tt>step="increment"</tt> veya
<tt>step="decrement"</tt> kullanın.</p>
<p><b>Tek bir koşulu hemen denemek için</b> nesneye dönüp <b>Kontrol → Test kodu</b>
yolunu izleyin. Mevcut oturum için üretilen kodu açık oturum bloğuna ekleyin.
<b>Tam betik</b> çalıştırıldığında yeni bir laboratuvar oturumu açar.
Kurulum ve çağrı örnekleri <tt>docs/sikulix_automation.md</tt> içindedir.</p>
<p><b>Bir şey çalışmadığında</b> önce fonksiyonun ilk satırındaki parametreleri okuyun.
Modül bulunamıyorsa dosyanın bulunduğu klasörü, değişken bulunamıyorsa katalogdaki Python adını
kontrol edin. Yalnızca bölge döndüren taslaklar konum ve boyutu verir. Değer okuma
ve değiştirme desteğini ilgili nesnenin işlem düğmelerinden kontrol edin.</p>

<h3>Okuma ve değiştirme nasıl çalışır?</h3>
<p><b>Oku</b> geçerli durumu tekrar alır. Sağ üstte yalnız kullanılabilen işlemler görünür.
Erişilebilirlik verisi, uygulamanın paylaştığı model ve ekran ölçümü farklı kaynaklardır.
Bir alanı düzenlemek tek başına kalıcı kayıt anlamına gelmez. Uygulamanın onayını kontrol edin.
Canlı erişim yalnızca desteklenen sentetik laboratuvar uygulamalarıyla sınırlıdır.</p>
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
<p><b>First run</b> · Open Object Studio and the lab separately. Use the packaged
<tt>open-qt.bat</tt> or <tt>bash open-qt.sh</tt> to open a lab window.
Pick a field, read its details and export the catalog. For automation, jump to
<a href="#drafts">function templates</a> or the <a href="#example">example call</a>.</p>
<h3>1. Find your first object</h3>
<p>Keep the lab window visible. Choose <b>Pick Element</b> (Ctrl+1), then click an object.
New objects enter the catalog. Existing records are selected. Press Esc to cancel.</p>
<h3>2. Explore a window</h3>
<p>Choose <b>Live Capture</b> (Ctrl+2), then click inside the window. Its name appears at
the top and the count appears below. Browse tabs and secondary windows. Press Ctrl+2 again to stop.</p>
<p>You can select the bundled Qt, JavaFX, Swing and AWT lab windows after launching them directly with Python or Java.
If capture fails, check the account and desktop. AT-SPI requires a shared accessibility bus.
<b>JavaFX Preloader</b> identifies a separate helper loaded at lab startup.
It cannot connect to an already running window.
A window without children may not publish its controls. Use <b>Highlight</b> where supported.
Change the highlight duration in Settings.</p>
<h3>Read the scan report</h3>
<p>Stop Live Capture and open <b>Scan report</b> at the bottom.
The report keeps the latest observations for each locator, including windows and hidden objects.
The live counter tracks only locators confirmed visible. Total read time includes completed
passes and excludes idle time between them.</p>
<p>Choose a filter on the left. An object can appear in several filters.
<b>Missing or generic label</b> includes empty names and names such as “Input 2”.
Object Studio can use a related label or a unique technical ID within the same tab and group
to generate a Python name. Check the original in <b>Properties → Source label</b>.</p>
<p><b>Match confidence</b> describes the evidence in this scan. A unique technical ID or
unique provider-linked label gives high confidence. A distinctive name in context or a
label inferred from layout gives medium confidence. Weak evidence gives low confidence.
Missing counts give an unknown result. <b>Ambiguous</b> means multiple objects share a
locator. Use <b>Go to Object</b> on a unique match to inspect the evidence.
Repeat the scan to confirm that the object can be identified again.</p>
<h3>3. Inspect and name a record</h3>
<p>Search by label, value, Python name or scope. Use <b>All types</b> to narrow results
by technical type, such as <code>textbox</code>, <code>combobox</code>, <code>comboboxlist</code>
or <code>tab</code>. Use the adjacent arrows to collapse or expand every branch. Choose
<b>Table View</b> or <b>Tree View</b> in the lower-left panel to switch layouts. Drag the
divider to resize either panel. Hold Ctrl or Shift to select multiple objects.</p>
<p>The <b>label</b> comes from the application. The <b>locator</b> identifies the object in
its observed scope. The <b>Python name</b> is its catalog alias. Press F2 to edit, Enter
to save or Esc to discard a draft. Orange text marks a draft and a brief red highlight
explains an invalid or duplicate name. Use the copy icon to copy the saved name. Right-click
a window or tab in the tree to rename it in the catalog.</p>
<p>Open <b>Properties</b> to inspect values, approximate color families and their sources.
<b>Hidden</b> means the object is currently out of view. <b>Unknown</b> means the data
could not be verified. <b>Unsupported</b> means the provider does not expose the data.</p>
<h3>4. Read, change and verify</h3>
<p>After capture stops, choose <b>Name</b>. Use <b>Write</b> and <b>Apply Text</b>, then
<b>Read</b> to confirm the current edit. Select the application's separate <b>Apply</b> button
and use <b>Click</b>. Read <b>Status</b> and check that its value starts with <b>Applied:</b>
and includes your text. Use <b>Check</b> on an object and enter the property, expected
value and timeout. The default timeout is two seconds. Choose <b>Last confirmed value</b>
to check what the application committed. While the check runs, you can edit the application or
browse other objects. The result shows the matching value or, at timeout, the expected
and last read values. Cancel or start another action to stop waiting.
Open <b>Activity</b> to investigate warnings.</p>
<p>Press <b>Enter</b> to submit an edit and <b>Shift+Enter</b> to insert a line break.
Temporary warnings clear after five seconds. The Activity tab keeps the details.</p>
<h3>5. Inspect options and table cells</h3>
<p>Search captured values in <b>Options</b>. To change the application's selection, use the
<b>Apply Selection</b> button or double-click a search result. The selector shows up to ten
rows. <b>Check</b> refreshes the available options. In <b>Table Data</b>, click a column heading to sort locally or
enter the original one-based row and column and click <b>Go</b>. Copy individual cells or
the displayed table as CSV or JSON. To verify a row, choose visible columns and enter the expected
values. All values must match the same row. Select <b>Deployment Tree</b> under
<b>Advanced → Defaults</b> to see all branches in the Inspector's <b>Tree</b> tab.
Double-click a node or use <b>Select</b> to select it in the application. The branch actions
expand or collapse that branch in the application. Select a <b>group</b> record in the
object tree to read its screen region.</p>
<h3>6. Export and reopen a catalog</h3>
<p>Click the <b>warning count</b> at the bottom and filter by warning type.
Use <b>Go to Object</b> to inspect a record. For duplicate names, type a new name and press Enter.
Use <b>Suggest Name</b> to fill a missing label or Python name from the object's context.
For ambiguous locators, compare windows, tabs and groups. Preview warnings list only objects
included in the export. Refresh the preview after editing.</p>
<p>In <b>Export</b>, choose the scope, preview the data, review the destination and save.
A project named <b>sample</b> produces <tt>sample_objects_lib.sikuli/sample_objects_lib.py</tt>.
Each dictionary uses the object’s Python name, even when you select only some fields. Choose <b>Go to object…</b>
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
saved catalog with <b>Open Reference…</b>. Change the application, capture its new state and
click <b>Compare</b> to review the previous and current values.</p>
<h3><a name="drafts"></a>8. Prepare a function template</h3>
<p>Open <b>Export → Test templates</b> and choose an output on the left. The generated
Python code appears on the right. Opening or importing the file loads its function
definitions. Your test calls the functions when it is ready to interact with the lab.</p>
<p><b>One type</b> · Select <tt>textbox</tt>, for example. The <b>Generic template</b>
takes a single object as the second argument to <tt>check_textbox</tt>. You can generate it
before scanning. If you bind a catalog variable, the function takes the catalog module
and resolves that variable internally. A sole eligible object may be selected automatically.
Check whether the signature says <tt>target</tt> or <tt>objects</tt> before copying.</p>
<p><b>All templates</b> · Saves one function per type in <tt>object_studio_templates.py</tt>.
It keeps your bindings for individual types. Types without a binding use generic functions.</p>
<p><b>Test module from catalog</b> · Generates one function per eligible object.
An object named <tt>name_field</tt> gets a <tt>check_name_field</tt> function. Use this option
when you need separate tests for several objects of the same type. Review the count of
excluded objects. Give each object a valid, unique Python name and verify its locator
matches a single object.</p>
<p><b>Copy code</b> copies the displayed block. <b>Export…</b> creates a new file
in a folder you choose. Choose another folder if a file with the same name exists.
After renaming objects, export the catalog and regenerate functions that refer to it.</p>
<h3><a name="example"></a>9. Call your first function</h3>
<p>Add the package root, <tt>examples</tt> and <tt>examples/playground_objects_lib.sikuli</tt>
to your script’s Python search path. Open a session with
<tt>from object_studio.fixture_client import Fixture</tt> and
<tt>with Fixture(package_root, "qt") as session:</tt>. Paste these lines into an open Qt lab session,
inside the <tt>with Fixture(...) as session:</tt> block. The first call writes and checks
the text. The second call checks the value again.</p>
<pre>import playground_objects_lib as objects
from object_studio_templates import check_textbox

field = objects.qt_settings_window_general_name_textbox
check_textbox(session, field, u"Demo", text=u"Demo", seconds=5)
check_textbox(session, field, u"Demo")</pre>
<p><tt>session</tt> is the open session. <tt>field</tt> is a single exported object.
<tt>u"Demo"</tt> is the expected text, <tt>text</tt> supplies the new text and
<tt>seconds</tt> is the maximum wait for a match. The default is 2 seconds.
Use <tt>clear=True</tt> to clear the field first. To check clearing alone, pass
<tt>u""</tt> as the expected value. The catalog retains its original snapshot.
Use <tt>session.get(field)</tt> to read the current value.</p>
<p>The packaged <tt>examples/object_studio_catalog_checks.py</tt> is an example of
<b>Test module from catalog</b>. To check the same field, keep the
<tt>objects</tt> import and open session above. Pass the whole catalog module this time.</p>
<pre>from object_studio_catalog_checks import check_qt_settings_window_general_name_textbox

check_qt_settings_window_general_name_textbox(session, objects, u"Demo")</pre>
<p><b>What should I pass?</b><br>
<b>Checkbox</b> · Use <tt>True</tt> for checked or <tt>False</tt> for unchecked.
Add <tt>change=True</tt> to set the state.<br>
<b>List and combo box</b> · Pass the expected selection as a list like <tt>[u"Books"]</tt>.
Use <tt>[]</tt> for no selection or <tt>choose=u"Books"</tt> to select an item.
A scrollable combo box needs the exact, unique option text.<br>
<b>Table</b> · <tt>expected_row={"ID": "3", "Quantity": "15"}</tt> looks for both values
in the same row. Use your table's actual column names and values.<br>
<b>Tree</b> · Use the full path from the options to distinguish nodes with identical names.<br>
<b>Slider and spin box</b> · Pass <tt>new_value</tt> to set a value. For a single spin box step,
use <tt>step="increment"</tt> or <tt>step="decrement"</tt>.</p>
<p><b>To try one condition first</b>, return to the object and open <b>Check → Test code</b>.
Paste the current-session code into an open session. <b>Full script</b> opens a new lab
session when run. See <tt>docs/sikulix_automation.md</tt> for setup and call examples.</p>
<p><b>If a call fails</b>, check its signature first. For a missing module, check the
folder on the Python search path. For a missing variable, check the name in the catalog.
Region templates report position and size. Use the object's action buttons to check
whether the provider exposes reading or editing.</p>

<h3>How reads and changes work</h3>
<p><b>Read</b> refreshes the observation. Available operations appear at the top right.
Accessibility, application models and screen measurements are distinct sources.
Editing a field does not confirm persistence. Check the application’s acknowledgement.
Live access is limited to supported synthetic lab applications.</p>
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
    inventory = dict(role="combobox", alias=suggestion("Settings Window", "Lists", "", "comboboxlist", "Inventory Option"),
                     properties={"options": property_value(["Örnek 04 · Long multi word inventory option"], "supported")})
    entries = [(translate("Pencere"), "settings_window")]
    entries.extend((translate(ROLES[role]), suggestion("Settings Window", tab, "", role, name))
                   for role, tab, name in examples)
    entries.extend((translate("Açılır liste öğesi"), name) for name in option_names(inventory).values())
    lines = "".join("<li>{} · <tt>{}</tt></li>".format(escape(title), escape(name)) for title, name in entries)
    if language() == "en":
        intro = ("<h3>Window details and Python names</h3>"
                 "<p>Select a window at the top of the tree to see its title, last position, size, application identity and "
                 "available process and native window IDs. The latter IDs apply to the current session. "
                 "Rename a window or tab from its details to update its scope and generated names. Custom aliases are preserved.</p>"
                 "<p>The window's Python name is the prefix for every generated name in that window. Tab, group and label add scope. An associated label or a stable identifier "
                 "can supply the name. Current values and snapshot coordinates stay separate.</p>"
                 "<p>A control with a reported measurement relationship gets a <code>_unit_button</code> name, "
                 "such as <code>settings_window_temperature_temperature_unit_button</code>. "
                 "The recorded type continues to describe the control, for example <code>combobox</code>.</p>"
                 "<p>In Validation, enter a value from 10 to 100. Red marks invalid input, green a valid draft and "
                 "the normal theme color a value accepted by Apply.</p>")
    else:
        intro = ("<h3>Pencere ayrıntıları ve Python adları</h3>"
                 "<p>Ağaçtaki pencereyi seçerek başlığını, son konumunu, boyutunu, uygulama kimliğini ve biliniyorsa "
                 "süreç ve yerel pencere kimliklerini görün. Süreç ve pencere kimlikleri oturuma özeldir. "
                 "Pencere veya sekmeyi ayrıntılardan yeniden adlandırınca kapsam ve otomatik adlar güncellenir. "
                 "El ile verilen özel Python adları korunur.</p>"
                 "<p>Pencerenin Python adı, o penceredeki tüm otomatik adların başına gelir. Sekme, grup ve etiket kapsamı tamamlar. İlişkili etiket veya "
                 "sağlayıcının sabit kimliği de adlandırmaya yardımcı olur. Güncel değer ve anlık koordinatlar ayrı kalır.</p>"
                 "<p>Bir ölçümle ilişkisi bildirilen birim seçicinin adı <code>_unit_button</code> ile biter. "
                 "Örnek ad <code>settings_window_temperature_temperature_unit_button</code>. "
                 "Kayıttaki tür, örneğin <code>combobox</code>, denetimin davranışını göstermeye devam eder.</p>"
                 "<p>Validation alanına 10 ile 100 arasında bir değer girin. Kırmızı geçersiz girdiyi, "
                 "yeşil geçerli taslağı ve normal tema rengi Apply ile kabul edilen değeri gösterir.</p>")
    return intro + "<ul>" + lines + "</ul>"


def help_html():
    return (HELP_EN if language() == "en" else HELP) + naming_guide()
