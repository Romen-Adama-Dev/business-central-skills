# Run in the AL project. Never installs anything.
foreach ($exe in @('python', 'python3', 'py')) {
    $cmd = Get-Command $exe -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($cmd) {
        & $cmd.Source -c 'import sys; sys.exit(sys.version_info < (3,10))' 2>$null
        if ($LASTEXITCODE -eq 0) {
            & $cmd.Source (Join-Path $PSScriptRoot 'doctor.py') @args
            exit $LASTEXITCODE
        }
    }
}
Write-Output 'MISSING Python 3.10+ (runs the helpers). Install it and rerun.'
Get-Content (Join-Path $PSScriptRoot 'python-fix.md')
exit 2
