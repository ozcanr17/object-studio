# Sentetik Java Component Playground

Bağımsız, gerçek Java 11 Swing GUI test uygulaması. Her veri uydurma, genel amaçlı ayarlar ve envanter örneği. özel harita, özel sistem, gerçek ağ veya gerçek veri yok. Java fixture'ın kendi kodu içinde stabil ve okunabilir component name/accessible name tanımları kullanılabilir. GTK3 ile de daha küçük karşılaştırma fixture'ı yazılacak.

## Pencereler ve sekmeler
1. Settings Window / General: Name text field, Description text area, Enabled checkbox, Apply/Reset buttons, iki radio seçeneği, toggle, salt okunur Status.
2. Appearance: Theme combo (Dark Mode, Light Mode, System Default), Font Size alanı, tekrar eden Apply label, renk örnekleri.
3. Lists: en az 60 sentetik çok kelimeli seçenekli kaydırılabilir combo; JList; 40 satırlı JTable (ID, Name, Category, Value); arama ve seçim geri bildirimi.
4. Validation: numeric field, geçersiz değerle kırmızı border/foreground örneği, pasif ve salt okunur alanlar. Uygula ve reset davranışı. Geçerli ve geçersiz durumun açık label'ı.
5. Advanced: lazy-loaded panel; sekme ilk açıldığında bileşenler yaratılır. Aynı label'lı iki farklı panel; bir bileşen dinamik olarak kaldırılıp yeniden yaratılır.
6. Graphics: JPanel üzerinde yalnızca daire, kare, üçgen ve renk örnekleri çiz. Ayrı erişilebilir nesneler olarak sunulmayan şekillerin sınırını göster. Standart reset düğmesi ayrı widget olsun.
7. Secondary Window: Name ve Apply gibi aynı label'ları içeren ikinci pencere; kapsam/çakışma testine yarar.

## Fixture test sözleşmesi
Kontrollerin davranışları kararlı ve tekrarlanabilir olsun. Reset bütün fixture state'ini varsayılan duruma getirir. Kendi fixture kodunun sunduğu beklenen sonuçlar test oracle olarak kullanılabilir. Fixture'ın pencere adı ve süreç bilgisi test harness tarafından kaydedilir. Yalnızca harness tarafından başlatılmış fixture oturumuna erişim; üçüncü taraf uygulamaları inceleme yok.

## Çalıştırma
`playground/java/build.sh` Java 11 ile sentetik fixture jar'ı üretir; `java -jar ...` çalıştırır. Derleme logları gerçek tutulur. `playground/gtk/` fixture'ı Python kaynak kodundan başlar. Kullanıcıya gerçek masaüstünde örnekleri nasıl açıp gözlemleyeceği README'de anlatılır. Java ATK köprüsü yoksa bunu belgeleyip GTK fixture ile ilerle; köprü için onaysız kurulum veya sistem ayarı değiştirme yapma.

## Windows + Linux güncellemesi
Aynı Swing kaynak kodu her iki platformda Java 11 ile çalışmalı. `build.ps1` ve `build.sh` sağla; Java dışında uygulama koduna build zorunluluğu yok. Qt ile iki platformda çalışabilen küçük ikinci sentetik fixture oluştur; GTK fixture Linux'a özgü karşılaştırma olarak isteğe bağlı. Windows Java accessibility ile Linux ATK köprüsü farklıdır; gerçek destekleri ayrı raporla.
