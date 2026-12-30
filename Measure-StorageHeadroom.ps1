# SPDX-License-Identifier: Apache-2.0
# Original fixture-only storage planning calculation; no system collectors.
# Run in a separate pwsh -NoProfile -File process, never dot-source.
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'

function Convert-StrictInteger {
    param([object] $Value)
    if ($Value -isnot [string] -or $Value -cnotmatch '\A(?:0|[1-9][0-9]{0,12})\z') {
        throw 'invalid-input'
    }
    [long] $number = 0
    if (-not [long]::TryParse($Value, [Globalization.NumberStyles]::None,
            [Globalization.CultureInfo]::InvariantCulture, [ref] $number)) {
        throw 'invalid-input'
    }
    if ($number -gt 1000000000000L) { throw 'invalid-input' }
    return $number
}

function Get-FreeBand {
    param([long] $Remaining, [long] $Total)
    # Decimal arithmetic prevents overflow and avoids floating-point rounding
    # at a band boundary. No raw sizes or exact percentages leave the report.
    $percent = [long] [Math]::Floor(([decimal] $Remaining * 100) / [decimal] $Total)
    if ($percent -lt 5) { return '0-4%' }
    if ($percent -lt 10) { return '5-9%' }
    if ($percent -lt 20) { return '10-19%' }
    if ($percent -lt 50) { return '20-49%' }
    return '50-100%'
}

function Get-DeficitBand {
    param([long] $Deficit)
    if ($Deficit -eq 0) { return 'none' }
    if ($Deficit -lt 1024) { return 'under-1-GiB' }
    if ($Deficit -lt 10240) { return '1-to-under-10-GiB' }
    if ($Deficit -lt 102400) { return '10-to-under-100-GiB' }
    return '100-GiB-or-more'
}

try {
    # "args" is deliberately used instead of typed script parameters so
    # malformed argument values do not get echoed in binding diagnostics.
    if ($PSVersionTable.PSVersion.Major -lt 7 -or $args.Count -ne 5) {
        throw 'invalid-input'
    }
    $total = Convert-StrictInteger $args[0]
    $free = Convert-StrictInteger $args[1]
    $planned = Convert-StrictInteger $args[2]
    $reserve = Convert-StrictInteger $args[3]
    $minimumPercent = Convert-StrictInteger $args[4]
    if ($total -eq 0 -or $free -gt $total -or $reserve -gt $total -or $minimumPercent -gt 100) {
        throw 'invalid-input'
    }

    $percentageReserve = [long] [Math]::Ceiling(([decimal] $total * [decimal] $minimumPercent) / [decimal] 100)
    $requiredReserve = [Math]::Max([long] $reserve, [long] $percentageReserve)
    $fits = $planned -le $free
    $remaining = [Math]::Max(0L, [long] ($free - $planned))
    $deficit = [Math]::Max(0L, [long] ($planned + $requiredReserve - $free))
    $absoluteMet = $null
    $percentageMet = $null
    $freeBand = $null
    if ($fits) {
        $absoluteMet = $remaining -ge $reserve
        $percentageMet = $remaining -ge $percentageReserve
        $freeBand = Get-FreeBand $remaining $total
    }
    $ready = $fits -and ($deficit -eq 0)
    $status = if ($ready) { 'policy-met' } elseif (-not $fits) { 'insufficient-capacity' } else { 'reserve-not-met' }

    $report = [ordered] @{
        schema = 1
        status = $status
        allocation_fits = $fits
        absolute_reserve_met = $absoluteMet
        percentage_reserve_met = $percentageMet
        remaining_free_band = $freeBand
        deficit_band = (Get-DeficitBand $deficit)
    }
    Write-Output (ConvertTo-Json -InputObject $report -Compress -Depth 3)
    if ($ready) { exit 0 }
    exit 1
} catch {
    # Never echo the exception, raw arguments, path, host or runtime details.
    Write-Output '{"schema":1,"status":"invalid-input"}'
    exit 2
}
