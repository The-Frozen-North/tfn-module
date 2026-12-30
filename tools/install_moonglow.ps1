# Downloads the latest Windows release of the Moonglow Toolset into Destination.
# The control panel runs this the first time you open Moonglow, and to update it.
param(
    [Parameter(Mandatory = $true)]
    [string]$Destination
)

$ErrorActionPreference = 'Stop'

$release = Invoke-RestMethod `
    -Uri 'https://api.github.com/repos/jadzziaa/moonglow-toolset/releases/latest' `
    -Headers @{ 'User-Agent' = 'tfn-module' }
$asset = $release.assets |
    Where-Object { $_.name -like '*-windows-x64.zip' } |
    Select-Object -First 1
if (-not $asset) {
    throw 'The latest Moonglow release has no Windows x64 zip file.'
}

$zip = Join-Path ([System.IO.Path]::GetTempPath()) 'moonglow-windows-x64.zip'
try {
    Invoke-WebRequest -Uri $asset.browser_download_url -OutFile $zip -UseBasicParsing
    if (Test-Path $Destination) {
        Remove-Item -Recurse -Force $Destination
    }
    New-Item -ItemType Directory -Force -Path $Destination | Out-Null
    Expand-Archive -Path $zip -DestinationPath $Destination -Force
    if (-not (Test-Path (Join-Path $Destination 'moonglow.exe'))) {
        throw 'The downloaded release did not contain moonglow.exe.'
    }
} finally {
    if (Test-Path $zip) {
        Remove-Item -Force $zip
    }
}

Write-Host "Downloaded Moonglow $($release.tag_name) to $Destination"
