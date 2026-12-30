# PowerShell Admin Toolkit · Storage Headroom

An independent, read-only, fixture-first PowerShell 7 utility for estimating
whether a planned **additional** storage allocation fits while retaining a
chosen absolute and percentage free-space reserve. No operating-system,
disk, service or network collector is included. This is not a storage-health
check, prediction of future usage, or approval to provision/resize/delete
anything.

## English

Use a separate PowerShell 7 process on an authorized local computer. All
values are decimal integer **MiB** (1 MiB = 1,048,576 bytes), except the final
integer percentage. The five positional arguments are:

1. Total capacity MiB (1 to 10^12)
2. Currently free MiB (0 to total)
3. Planned additional allocation MiB (0 to 10^12)
4. Absolute free-space reserve MiB (0 to total)
5. Minimum free-space percentage (0 to 100)

Use canonical ASCII digits with no sign, fraction, whitespace or extra fields.
Supply only fictional or explicitly authorized non-sensitive values. The
script does not read host inventory or accept filenames/hostnames/credentials.
Do not dot-source. Input arguments can appear in the terminal history or
process list; never enter confidential values or publish real inputs/reports.

Fictional example:

```powershell
pwsh -NoLogo -NoProfile -NonInteractive -File ./Measure-StorageHeadroom.ps1 10240 5120 1024 512 10
```

Expected output:

```json
{"schema":1,"status":"policy-met","allocation_fits":true,"absolute_reserve_met":true,"percentage_reserve_met":true,"remaining_free_band":"20-49%","deficit_band":"none"}
```

The required reserve is the larger of the absolute reserve and the percentage
reserve rounded **up** to the next whole MiB. The allocation fits only if
planned <= free. A "policy-met" report means those explicitly supplied
capacity/reserve figures satisfy the calculation. It does not authenticate
the input, validate actual filesystem capacity, predict thin-provisioning,
snapshot, filesystem overhead or future utilization, or verify a safety
margin selected by an owner.

Output is one compact JSON object with deterministic field order and
coarse free/deficit bands rather than exact storage values. No input
identifiers, raw capacity values, paths or names are repeated. The deficit
band represents additional space needed for the plan plus the required
reserve. If allocation exceeds available free space, remaining free band
and both reserve booleans are null (not applicable), not a misleading pass.
Coarse bands are still potentially sensitive; this is data minimization,
not a promise of anonymity. For malformed input the script emits only
`{"schema":1,"status":"invalid-input"}`. The enclosing shell/runtime itself
can display diagnostics for invalid invocation syntax outside the script.

Exit codes: 0 policy met; 1 insufficient allocation or reserve; 2 invalid
input or script-level calculation error. No changes, remote connections,
credentials, external modules, or network calls.

## Deutsch

Dieses unabhängige Werkzeug berechnet den Platzbedarf ausschließlich aus
fünf ausdrücklich übergebenen Zahlen: Gesamtkapazität, freier Speicher,
geplante zusätzliche Belegung, absolute Reserve (jeweils MiB) und
Mindestreserve in Prozent. Syntax und Grenzen stehen oben. Es liest keine
Datenträger, Dienste, Rechnernamen oder Anmeldedaten aus und verbindet sich
mit keinem Ziel. Es nimmt keine Änderungen vor.

Die Prozentreserve wird auf ganze MiB aufgerundet; die höhere der beiden
Reserven gilt. Ein Ergebnis „policy-met“ bedeutet nur, dass die eingegebenen
Zahlen die gewählte Regel erfüllen. Bei nicht ausreichendem Platz sind
verbleibender Prozentbereich und Reserveprüfungen nicht anwendbar (null).
Ausgegeben werden grobe Bereiche, keine exakten Kapazitäten oder
Hostkennungen. Diese Bereiche können trotzdem vertraulich sein. Nur
synthetische oder ausdrücklich freigegebene nicht vertrauliche Angaben
verwenden, niemals echte Kundendaten in der Kommandozeile oder im Repository.
Keine Freigabe zur Datenträgeränderung, kein Nachweis der realen Gesundheit.
Rückgabecodes 0 = Regel erfüllt, 1 = Platz/Reserve unzureichend, 2 = Eingabe
ungültig oder Skriptfehler.

## Türkçe

Bu bağımsız araç yalnız açıkça verilen beş sayıyı değerlendirir:
toplam kapasite, boş alan, planlanan ilave kullanım, mutlak rezerv
(hepsi MiB) ve asgari yüzde rezervi. Sayı biçimi ve sınırlar yukarıdadır.
Disk, servis, cihaz adı, kimlik veya parola toplamaz; uzak bağlantı kurmaz,
sistemde değişiklik yapmaz. Yüzde rezervi yukarı yuvarlanır ve iki rezervden
büyük olan uygulanır.

“policy-met” yalnız girilen değerlerin seçilmiş kurala uygunluğudur.
Gerçek disk sağlığı, thin provisioning, snapshot, donanım ya da gelecekteki
tüketim doğrulanmaz. Yer yetmezse kalan yüzde bandı ve rezerv sonuçları
null olur. Çıktı tam sayıları ve cihaz adlarını değil kaba bantları verir;
bunlar da hassas olabilir. Yalnız sentetik veya açıkça izinli, gizli olmayan
değerler kullanın. Gerçek kayıtları GitHub'a koymayın. Komut argümanları
kabuk geçmişinde veya işlem listesinde görünebilir. Kod 0 = kural uygun,
1 = alan/rezerv yetersiz, 2 = geçersiz girdi/hesaplama hatası.

## Tests / Prüfung / Testler

Python 3 standard library test harness; an already installed `pwsh` on
PATH is required for actual CLI tests. No dependency installation. Run:

```sh
python3 -m unittest discover -s tests -v
```

The independent Python arithmetic contract runs without PowerShell.
If `pwsh` is missing, three actual-runtime tests are explicitly skipped;
a skipped run is **not** PowerShell acceptance.

Verified 30 Dec 2026 in an isolated Linux PowerShell **7.4.22** runtime:
7 test methods passed; 54 actual CLI subprocess invocations (30 valid,
22 invalid, 2 deterministic/redacted repeats); 53,100 independent exhaustive
small-number oracle cases plus boundary/examples. Native PowerShell AST
parse and explicit command-name allowlist passed. No Windows, macOS,
PowerShell 5.1, live disk, service or remote environment was tested.
Cross-platform intent targets PowerShell 7; actual Windows/macOS acceptance
remains pending.

## License and provenance

Apache-2.0, original standalone calculation/source and synthetic tests.
No existing ShadowDock/Domain Studio code, client data, identifiers,
third-party code, binaries, or dependencies included. The Apache license
text is included unchanged. The earlier public evidence-validator tools
address different scopes; this is a numerical storage reserve calculation,
not an evidence/status aggregator.
