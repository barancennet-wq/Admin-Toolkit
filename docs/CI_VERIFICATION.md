# Admin Toolkit native CI verification

Prepared for the existing public repository [Admin-Toolkit](https://github.com/barancennet-wq/Admin-Toolkit)
only (repository ID 1518560395). The workflow is a private candidate until
reviewed/published by its owner. No hosted job has been started or verified
by this preparation.

## Scope and reproducibility

- Pushes on main and manually dispatched main runs only; exact repository
  name/ID plus explicit public, not-private and not-fork checks. Missing
  visibility or other scope mismatch skips the job before allocating a
  matrix runner. A skipped job is not test evidence.
- Standard GitHub-hosted ubuntu-24.04 (x64), macos-15 (arm64),
  windows-2025 (x64), no private/larger/self-hosted runner. GitHub's
  [billing documentation](https://docs.github.com/en/actions/concepts/billing-and-usage)
  and [standard runner table](https://docs.github.com/en/actions/how-tos/write-workflows/choose-where-workflows-run/choose-the-runner-for-a-job)
  describe no compute charge for these standard runners in public
  repositories. These terms were checked 2026-12-30; recheck before enabling
  and stop if visibility, terms or available runner labels change.
- One read-only contents permission; no external action except the
  official, full-SHA pinned [checkout v7.0.1](https://github.com/actions/checkout/releases/tag/v7.0.1)
  at [3d3c42e5aac5ba805825da76410c181273ba90b1](https://github.com/actions/checkout/commit/3d3c42e5aac5ba805825da76410c181273ba90b1).
  Official release lists signed commit and security fixes. Reviewed exact
  [action manifest](https://github.com/actions/checkout/blob/3d3c42e5aac5ba805825da76410c181273ba90b1/action.yml)
  (blob 5b0524f730db83f9513c18ab31a6c086c7239076) and relevant
  [credential cleanup source](https://github.com/actions/checkout/blob/3d3c42e5aac5ba805825da76410c181273ba90b1/src/git-source-provider.ts)
  (blob b9c1d3575135fcb2aa0fac36662c400efeb6d8e3): credential removal when
  persistence is false, unsafe PR checkout off, node24 runtime. This is
  a targeted option/source review, not a full audit of upstream bundled
  dependencies. No PAT, SSH key, secrets, artifact/cache upload, dependency
  install, remote writes, untrusted script interpolation or PR execution.
  Checkout uses the short-lived read-only job token, does not persist it,
  and does not fetch LFS, submodules or tags. Fresh runner checkout has
  clean=false to avoid cleanup commands.
- Per-job timeout 10 minutes, static three-host matrix, superseded runs
  cancelled. Uses only preinstalled Python/PowerShell 7 from standard
  runner image. Official image inventories:
  [Ubuntu](https://github.com/actions/runner-images/blob/main/images/ubuntu/Ubuntu2404-Readme.md),
  [macOS](https://github.com/actions/runner-images/blob/main/images/macos/macos-15-arm64-Readme.md),
  [Windows](https://github.com/actions/runner-images/blob/main/images/windows/Windows2025-Readme.md).
  Images are mutable, not promised exact versions; actual versions and
  checked-out Git revision are logged. A missing runtime or unexpected
  test discovery/skip/failure fails the job rather than installing or
  incorrectly claiming success.
- Strict test entry point executes existing 12 actual native/contract test
  methods unchanged (130 actual PowerShell CLI invocations plus AST and
  arithmetic checks). Host event revision and designated hosted context
  rechecked in Python. Local gate self-tests are available separately.

## Windows-only bounded fixture

The Windows job additionally runs the native system Robocopy program with
the exact fixed list-only review tokens (/L always required) on a fresh
small fictional temp tree. No stored credentials, actual data, network
paths, copy-capable execution, mirror/purge/move, or removal operation.
It compares relative file/directory tree, file bytes via SHA256, sizes and
last-write timestamps before/after, including destination-only and
source-only entries and empty directory. Access-time is not asserted
because enumeration/reads can affect it. A nonfatal 0–7 return code is
necessary but insufficient: unchanged snapshots are independently
required. Robocopy output is not printed. Fixture directory is left for
ephemeral runner teardown, no explicit deletion. Run only on the exact
designated GitHub-hosted Windows job, never on a local user computer;
Linux/macOS log not applicable. Windows PowerShell 5.1, real file copies,
production systems, non-/L switches, and full Windows acceptance remain
NOT RUN.

Reference: [Microsoft Robocopy documentation](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/robocopy).

## Local review

Existing native tests may be run independently, including on an
authorized local Windows machine, without the hosted-only fixture:

    python -m unittest discover -s tests -v

On Linux/macOS, strict local gate (PowerShell 7 + Python on PATH):

    python3 -I -B ci/run_ci.py
    python3 -I -B ci/test_gate.py

Only after a reviewed publication to the existing public main branch,
verify that all three matrix jobs actually executed at the expected
public commit, each logged 12 tests/no skips and CI_ENTRYPOINT_PASS,
and the Windows job additionally logged WINDOWS_LIST_ONLY_PASS. Verify
runtime versions/logs and any failure before claiming compatibility.
A passing local result is not hosted or Windows evidence.

**Türkçe:** Bu aday yalnız mevcut açık Admin-Toolkit deposunda standart
ücretsiz GitHub runner'ları ile üç işletim sistemi için doğrulama
hazırlar. Windows üzerinde yalnız kurgusal geçici klasörlerde listeleme
kanıtı çalışır; gerçek kopyalama/silme yok. Yayın ve gerçek GitHub
çalıştırması henüz yapılmadı; başarılı yerel test Windows kabulü değildir.
