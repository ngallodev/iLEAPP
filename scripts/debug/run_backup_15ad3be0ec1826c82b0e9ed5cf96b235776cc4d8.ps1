param(
    [string]$OutputFolder = (Join-Path $PSScriptRoot '..\..\_debug_output\backup_15ad3be0ec1826c82b0e9ed5cf96b235776cc4d8'),
    [string]$Timezone = 'UTC',
    [string]$ItunesPassword
)

$ErrorActionPreference = 'Stop'
$repoRoot = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$python = Join-Path $repoRoot '.venv312\Scripts\python.exe'
$inputPath = 'E:\Backup\15ad3be0ec1826c82b0e9ed5cf96b235776cc4d8'
$itunesPassword = 'sk8orD1E'

New-Item -ItemType Directory -Force -Path $OutputFolder | Out-Null

$args = @(
    '-X', 'faulthandler',
    (Join-Path $repoRoot 'ileapp.py'),
    '-t', 'itunes',
    '-i', $inputPath,
    '-o', $OutputFolder,
    '-tz', $Timezone,
    '--itunes_password', $itunesPassword
)

& $python @args
