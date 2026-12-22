# EXPERIMENTAL. Only for a throwaway Windows BC container with the test toolkit.
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$Container,
    [Parameter(Mandatory)][string]$App,
    [Parameter(Mandatory)][string]$Tests,
    [Parameter(Mandatory)][guid]$TestAppId,
    [pscredential]$Credential
)
$ErrorActionPreference = 'Stop'
if ($Container -cnotmatch '\A[a-zA-Z0-9][a-zA-Z0-9_-]{0,62}\z') { throw 'Local container name only. No URLs.' }
if ($env:DOCKER_CONTEXT -or $env:DOCKER_HOST -or $env:DOCKER_TLS_VERIFY) { throw 'Remove Docker overrides in an isolated shell.' }
foreach ($path in @($App, $Tests)) {
    if ($path -notmatch '^[A-Za-z]:[\\/].+\.app\z' -or !(Test-Path -LiteralPath $path -PathType Leaf)) {
        throw 'Expected an absolute local .app file. Check doctor.ps1 and compile first.'
    }
}
if (!(Get-Command docker.exe -ErrorAction SilentlyContinue)) { throw 'Missing Windows Docker engine. See local-tests.md and doctor.ps1.' }
if (!(Get-Module -ListAvailable BcContainerHelper)) { throw 'Missing BcContainerHelper. See local-tests.md and doctor.ps1.' }
$old = $env:DOCKER_HOST
$result = Join-Path ([IO.Path]::GetTempPath()) ("al-" + [guid]::NewGuid() + ".xml")
try {
    $env:DOCKER_HOST = 'npipe:////./pipe/docker_engine'
    $info = docker.exe container inspect $Container | ConvertFrom-Json
    if ($LASTEXITCODE -ne 0 -or @($info).Count -ne 1) { throw 'Expected exactly one local container.' }
    $info = @($info)[0]
    if ($info.Name -cne "/$Container" -or $info.State.Running -isnot [bool] -or !$info.State.Running -or
        $info.Platform -ne 'windows' -or $info.Config.Labels.'bc-skills-disposable' -ne 'true') {
        throw 'Require a running local Windows container labelled bc-skills-disposable=true.'
    }
    Import-Module BcContainerHelper
    foreach ($file in @($App, $Tests)) {
        Publish-BcContainerApp -containerName $Container -appFile $file -sync -install -skipVerification *> $null
    }
    $options = @{containerName=$Container; extensionId=$TestAppId.ToString(); XUnitResultFileName=$result}
    if ($Credential) { $options.Credential = $Credential }
    Run-TestsInBcContainer @options *> $null
    $xml = New-Object System.Xml.XmlDocument
    $xml.XmlResolver = $null
    $xml.Load($result)
    $rows = @(foreach ($test in $xml.SelectNodes('//test')) {
        $line = $null
        if ([string]$test.SelectSingleNode('failure/stack-trace').InnerText -match '(?i)\bline\s+(\d+)') { $line = [int]$Matches[1] }
        [pscustomobject]@{test=$test.name; result=$test.result; message=$test.SelectSingleNode('failure/message').InnerText; line=$line}
    })
    if (!$rows.Count) { throw 'No tests in XUnit output.' }
    ConvertTo-Json -InputObject $rows -Compress
    if ($rows | Where-Object { $_.result -ne 'Pass' }) { exit 1 }
} finally {
    $env:DOCKER_HOST = $old
    if (Test-Path -LiteralPath $result) { Remove-Item -LiteralPath $result }
}
