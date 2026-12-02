$ErrorActionPreference = 'Stop'
$failed = 0
Get-Content -LiteralPath (Join-Path $PSScriptRoot 'SHA256SUMS.txt') | ForEach-Object {
    if ($_ -notmatch '^([a-f0-9]{64})  (.+)$') { throw 'Invalid manifest line' }
    $expected = $Matches[1]
    $path = Join-Path $PSScriptRoot $Matches[2]
    if (!(Test-Path -LiteralPath $path -PathType Leaf) -or (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLower() -ne $expected) {
        Write-Output "FAILED: $path"
        $failed++
    }
}
if ($failed) { throw "$failed file(s) failed verification" }
Write-Output 'All packaged files match SHA256SUMS.txt.'
