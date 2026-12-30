# Local verification receipt

30 December 2026. Original independent source, no native system inventory
or live environment data. No installation or network use.

- Actual PowerShell 7.4.22 Linux existing runtime.
- Native AST parser errors: 0. Command names exactly allowlisted:
  Convert-StrictInteger, ConvertTo-Json, Get-DeficitBand, Get-FreeBand,
  Set-StrictMode, Write-Output.
- All 7 unittest methods passed, no skips, 26.131 seconds.
- Actual process tests 54 invocations: 30 valid (including max 10^12,
  rounding, bands, fit/reserve distinction), 22 invalid (including control
  characters, private synthetic sentinel, huge and noncanonical numbers,
  wrong count, out-of-range values), 2 deterministic privacy-output repeats.
- Independent Python arithmetic oracle: 53,100 small-number combinations;
  additional boundary and example tests. This is not additional PowerShell
  runtime execution.
- Each actual invocation: exit code/JSON exact oracle match, one output
  line, no stderr, no raw private synthetic sentinel or source path.
- No Windows/macOS/PowerShell 5.1 or native collector acceptance.
- No real data, credentials, network calls, OS/disk/service queries,
  account changes or publication. Temporary runtime home is excluded.
