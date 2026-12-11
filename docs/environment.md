# Geliştirme ortamı

Ölçüm tarihi 11 Aralık 2026.

| Bileşen | Windows başlangıç envanteri | Proje içinde doğrulanan |
|---|---|---|
| OS | Windows 11 Home 10.0.26300, yapı 26300, x64 | Aynı masaüstü |
| Python | 3.13.14 Windows Store, 3.14.4 CPython | 3.11.7 x64, NuGet arşivinden çıkarılan proje içi çalışma zamanı ve `.venv` |
| PyQt5 / Qt | Her iki mevcut Python ortamında PyQt5 yok | PyQt5 5.15.11, Qt 5.15.2, SIP 12.17.0. ABI ve bağımlılıklar `pip check` ve gerçek Qt pencereleriyle kontrol edildi. |
| Java / Javac | Temurin 17.0.19 x64 | Temurin 11.0.33.1 x64. `javac --release 11` ve aynı JDK ile Swing testi geçti. |
| Windows erişilebilirlik | Yerel UI Automation, JDK ile gelen Java Access Bridge | Qt UI Automation ve Swing Java Access Bridge ayrı gerçek ağaçlardan okundu. Swing köprüsü sadece fixture JVM başlangıcında etkinleşir. |
| Git | 2.49.0.windows.1, başlangıç klasöründe depo ve Git kimliği yoktu | Yerel `main` ve depoya özgü geliştirme kimliği oluşturuldu. |

`python.org` taşınabilir CPython 3.6.8 arşivi ayrı bir test yorumlayıcısı olarak açıldı. Jython 2.7.4 standalone JAR, JDK 11 ile export çalışma zamanı kontrolünde kullanıldı. [CPython 3.6.8](https://www.python.org/downloads/release/python-368/) ve [Jython arşivi](https://www.jython.org/download).

`powershell -NoProfile -File .\tools\check_environment.ps1` Windows PowerShell’de yürütme politikası tarafından reddedildi. Kontrol edilen komut, OS, paket, Qt, Java ve mimari ölçümleri ayrı ayrı yapıldı. Proje içi kurulum onayla yapıldı. Yerel yürütme ilkesi ve OS Python’u değiştirilmedi. Etkileşimli kabuk kısıtlıysa uygulama `start.bat` ile başlatılabilir.

| Linux ortamı | Ölçüm |
|---|---|
| WSL Ubuntu 26.04 LTS x86_64 | `wsl -d Ubuntu -- bash -lc 'bash tools/check_environment.sh'` ile ölçüldü. glibc 2.43, Python 3.14.4, `gi` ve `sqlite3` içe aktarımı var. PyQt5, PyAT-SPI, Java ve Javac bulunmadı. `DISPLAY=:0`. |
| RHEL 8.10 x86_64 | Hedef referans Python 3.6.8, alternatif 3.11.7, Java 11.0.13, X11, GTK 3.22.30, PyAT-SPI 2.26, AT-SPI Core 2.28, PyQt5 5.15.0 API. Hedef VM’ye bu oturumda erişim bulunmadı. |
| CentOS | Ayrı hedef doğrulaması için VM ve sürüm envanteri bekliyor. |

Windows ve Linux wheel’lerinde aynı Qt dağıtımı bulunmayabilir. Windows x64 için seçilen Qt 5.15.2 wheel’i proje ortamında doğrulandı. Linux CPython 3.11 wheel listesi hedef VM’de doğrulanacak. RHEL Python 3.6 için dağıtım paketleri esas alınır. [PyQt5 Windows x64 wheel](https://pypi.org/project/PyQt5/5.15.11/) ve [Qt Linux wheel](https://pypi.org/project/PyQt5-Qt5/5.15.17/).
