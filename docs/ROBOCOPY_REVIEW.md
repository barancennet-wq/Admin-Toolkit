# Robocopy Review · PowerShell Admin Toolkit

## English

**Offline planning and return-code review only.** This original utility does not
execute Robocopy, open, enumerate, resolve, copy or delete files, query Windows,
connect to hosts, write logs, or accept arbitrary command options. Use a separate
PowerShell 7 process; never dot-source. Its preview is restricted to fictional
local-drive paths beginning with an uppercase `LAB-` root.

```powershell
pwsh -NoLogo -NoProfile -NonInteractive -File ./New-RobocopyReview.ps1 preview 'C:\LAB-Source\Docs' 'D:\LAB-Backup\Docs' tree
pwsh -NoLogo -NoProfile -NonInteractive -File ./New-RobocopyReview.ps1 interpret 7
```

Preview accepts exactly source, destination and `top` (top directory) or
`tree` (including empty subdirectories). Paths use an ASCII drive letter,
a literal backslash, a LAB-prefixed first component and at most six further
alphanumeric/underscore/hyphen components. Root paths, UNC, device paths,
relative/traversal, trailing dots/spaces, reserved device names, short-name
aliases, metacharacters and lexical overlaps are rejected. Prefix lookalikes
are allowed only at complete component boundaries. The lexical check cannot
identify mapped drives, volume aliases, mount points, hardlinks, reparse points,
junctions, symlinks, actual ACLs or available storage.

The fixed, nonexecuted review manifest: `/L` (list-only), `/COPY:DAT` (data,
attributes, times), `/DCOPY:DA` (directory data and attributes), `/XJ`
(exclude junctions), `/SL` (do not follow symbolic links to their targets),
`/R:0 /W:0` (no retries/wait), `/NP` (no progress display); tree adds `/E`.
There is no mirror, purge, move, destination cleanup, ACL/owner/audit copy,
log path, or user-supplied switch. These are review tokens, not an instruction
to execute or an actual Robocopy listing. Do not remove the list-only flag.
Neither the switches nor the lexical checks establish that an actual operation
would be safe. Live access and overwrites remain out of scope.

The interpretation input is a canonical, nonnegative decimal integer from 0
through 2147483647. Codes 0–7 are nonfatal; bit 1 represents copying, bit 2
additional destination objects, bit 4 mismatches (including code 4 inferred
from the documented combined codes). These are reported flags, not proof of
what the operation actually did. Codes 8 or greater indicate failure; unknown
high bits are not interpreted. Extra/mismatch flags require review, not
deletion. Successful or nonfatal return codes never prove complete copies,
content integrity, permissions, restore capability or backup validity.
A list-only run may report hypothetical outcomes.

Exit status from **this tool**, not Robocopy: 0 = plan generated or nonfatal
number interpreted; 1 = supplied failure return code; 2 = invalid input.
Every result is deterministic JSON, `verified:false`. No source/destination
input is echoed. Command arguments can be visible in process lists and
history, so use fictional examples only; do not input confidential paths.

Before any separately authorized Windows lab copy: resolve and confirm actual
roots and reparse points, check free space/access and existing destination
content, review overwrite policy and independent backup, review a real
list-only listing and return code, then separately compare authorized file
counts, sizes, hashes and required metadata/permissions. No automated execution
or Windows test is included. Windows/Windows PowerShell 5.1 acceptance is
NOT RUN; actual Linux PowerShell 7 logic tests are documented separately.

Official reference: [Microsoft Learn – Robocopy](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/robocopy).
Original Apache-2.0 implementation; no Microsoft source or third-party code
copied. Robocopy is a Microsoft Windows utility, not distributed here.

## Deutsch

Offline-Werkzeug für fiktive Kopierpläne und die Auswertung von
Robocopy-Rückgabecodes. Es führt Robocopy nicht aus und greift weder auf
Dateien noch auf Windows-Systeme oder Netzwerke zu. Die beiden obigen
Beispiele können in PowerShell 7 mit fiktiven `LAB-`-Pfaden getestet werden.
`top` beschränkt den Plan auf das Stammverzeichnis, `tree` schließt
Unterordner einschließlich leerer Verzeichnisse ein. Identische bzw.
lexikalisch überlappende Pfade, UNC, Gerätepfade, Traversal, Sonderzeichen
und reservierte Namen werden abgelehnt. Tatsächliche Laufwerkszuordnungen
oder Verknüpfungen werden nicht geprüft.

Die feste Optionsliste enthält stets `/L`; sie ist nur eine Vorschau und
keine auszuführende Befehlszeile. Keine Spiegelung, Löschung oder
Verschiebung. Rückgabecodes 0–7 bedeuten keine gemeldete Kopierfehlerschwelle;
zusätzliche Elemente oder Abweichungen sind zu prüfen. Ab 8 liegt ein Fehler
vor. Kein Code bestätigt die Integrität oder Vollständigkeit einer Kopie.
Vor einem gesondert genehmigten Labortest: Pfade, Verknüpfungen, Platz,
Berechtigungen, Zielbestand und Überschreibungsregeln prüfen; danach
Dateianzahl, Hashwerte und erforderliche Metadaten unabhängig vergleichen.
Das eigene CLI liefert 0/1/2 für Vorschau bzw. nichtfatalen Code / Fehlercode /
ungültige Eingabe. JSON enthält keine eingegebenen Pfade. Windows-Abnahme
NICHT DURCHGEFÜHRT; tatsächliche Linux-PowerShell-7-Tests separat dokumentiert.

## Türkçe

Bu araç yalnızca çevrimdışı, kurgusal Robocopy planını ve dönüş kodunu
değerlendirir. Robocopy çalıştırmaz; dosya okumaz, listelemez, kopyalamaz,
silmez; sisteme veya ağa bağlanmaz. Üstteki PowerShell 7 örneklerinde yalnız
`LAB-` ile başlayan kurgusal yerel yollar kullanılır. `top` sadece ilk
klasörü, `tree` boş klasörler dahil alt dizinleri kapsar. Aynı veya iç içe
yollar, UNC, aygıt yolları, üst dizin geçişi ve özel karakterler reddedilir.
Gerçek disk eşlemeleri veya bağlantılar kontrol edilmez.

Sabit seçenekler daima `/L` içerir ve yalnızca değerlendirme amaçlıdır;
çalıştırılacak komut değildir. Aynalama, silme, taşıma veya kullanıcıdan
serbest parametre alma yoktur. 0–7 kodlarında kopyalama hatası eşiği
bildirilmemiştir; fazla dosyalar ve uyumsuzluklar inceleme gerektirir.
8 ve üzeri hatadır. Hiçbir kod kopyanın doğruluğunu ya da eksiksizliğini
kanıtlamaz. Ayrı yetkilendirilmiş laboratuvar denemesinde gerçek yolları,
bağlantıları, boş alanı, izinleri, mevcut hedefi ve üzerine yazma politikasını
kontrol edin; dosya sayılarını, hash değerlerini ve gerekli meta verileri
bağımsız doğrulayın. Aracın çıkış kodları 0/1/2 sırasıyla plan veya hata
eşiğinin altındaki kod / hata kodu / geçersiz girdi anlamındadır.
JSON gerçek yol bilgisi içermez. Windows kabul testi YAPILMADI; gerçek Linux
PowerShell 7 mantık testleri ayrıca belgelenir.
