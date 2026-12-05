$ErrorActionPreference = 'Stop'
Set-Location 'D:/黑伞美工'
$runner = Join-Path $env:LOCALAPPDATA 'Programs/GIMP 3/bin/gimp-console-3.exe'
$env:PYTHONUTF8='1'
& $runner --new-instance --no-interface --no-splash --batch-interpreter=python-fu-eval -b "exec(open('D:/黑伞美工/tmp/gimp-1063-1066-r4/gimp.py',encoding='utf-8-sig').read())" --quit
exit $LASTEXITCODE
