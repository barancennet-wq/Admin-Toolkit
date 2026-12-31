# SPDX-License-Identifier: Apache-2.0
# Fictional, lexical dry-run planning; never calls Robocopy or touches a path.
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'

function Test-LabPath {
    param([object] $Value)
    if ($Value -isnot [string] -or $Value.Length -gt 180 -or
        $Value -cnotmatch '\A[A-Za-z]:\\LAB-[A-Za-z0-9][A-Za-z0-9_-]{0,30}(?:\\[A-Za-z0-9][A-Za-z0-9_-]{0,31}){0,6}\z') {
        return $false
    }
    foreach ($segment in $Value.Substring(3).Split('\')) {
        if ($segment -match '\A(?:CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])\z') { return $false }
    }
    return $true
}

function Test-Overlap {
    param([string] $First, [string] $Second)
    $comparison = [StringComparison]::OrdinalIgnoreCase
    return ($First.Equals($Second, $comparison) -or
            $First.StartsWith($Second + '\', $comparison) -or
            $Second.StartsWith($First + '\', $comparison))
}

function Write-Result {
    param([object] $Report)
    ConvertTo-Json -InputObject $Report -Depth 5 -Compress
}

try {
    if ($args.Count -eq 4 -and $args[0] -ceq 'preview') {
        if (-not (Test-LabPath $args[1]) -or -not (Test-LabPath $args[2]) -or
            (Test-Overlap $args[1] $args[2]) -or @('top','tree') -cnotcontains $args[3]) {
            throw 'invalid-input'
        }
        $options = @('/L','/COPY:DAT','/DCOPY:DA','/XJ','/SL','/R:0','/W:0','/NP')
        if ($args[3] -ceq 'tree') { $options += '/E' }
        Write-Result ([ordered]@{
            schema=1; mode='preview'; status='fictional-plan-only'; scope=$args[3];
            source='LAB-SOURCE-REDACTED'; destination='LAB-DESTINATION-REDACTED';
            options=$options; executed=$false; paths_resolved=$false; verified=$false;
            checks=@('confirm-authorized-roots','inspect-reparse-and-volume-mappings',
                'review-overwrite-and-extra-file-policy','confirm-free-space-and-access',
                'review-listing-and-robocopy-exit-code','independently-compare-content-and-metadata')
        })
        exit 0
    }
    if ($args.Count -eq 2 -and $args[0] -ceq 'interpret') {
        if ($args[1] -isnot [string] -or $args[1] -cnotmatch '\A(?:0|[1-9][0-9]{0,9})\z') { throw 'invalid-input' }
        [int] $code=0
        if (-not [int]::TryParse($args[1], [Globalization.NumberStyles]::None,
                [Globalization.CultureInfo]::InvariantCulture, [ref] $code)) { throw 'invalid-input' }
        if ($code -ge 8) {
            Write-Result ([ordered]@{schema=1;mode='interpret';status='copy-failure';code=$code;
                copied_flag=$null;extra_flag=$null;mismatch_flag=$null;verified=$false;
                next='review-log-and-resolve-failure-before-any-retry'})
            exit 1
        }
        $copied = [bool]($code -band 1)
        $extra = [bool]($code -band 2)
        $mismatch = [bool]($code -band 4)
        $status = 'nonfatal-no-copy-flag'
        if ($copied) { $status='nonfatal-copy-flag' }
        if ($extra -or $mismatch) { $status='nonfatal-review-required' }
        Write-Result ([ordered]@{schema=1;mode='interpret';status=$status;code=$code;
            copied_flag=$copied;extra_flag=$extra;mismatch_flag=$mismatch;verified=$false;
            next='review-log-and-independently-compare-content-and-metadata'})
        exit 0
    }
    throw 'invalid-input'
} catch {
    Write-Result ([ordered]@{schema=1;mode='invalid';status='invalid-input';verified=$false})
    exit 2
}
