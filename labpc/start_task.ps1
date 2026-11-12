# Start a WSL bash command on the lab PC as a one-shot scheduled task (survives SSH disconnects).
# State and output: E:\RTL_SecAudit\jobs\<Name>\{STATE.txt,command.txt,output.log}
#   powershell -ExecutionPolicy Bypass -File E:\RTL_SecAudit\start_task.ps1 -Name setup -Command "bash /mnt/e/RTL_SecAudit/lab.sh setup"
param(
    [Parameter(Mandatory = $true)][string]$Name,
    [Parameter(Mandatory = $true)][string]$Command
)
$ErrorActionPreference = 'Stop'
$jobs = 'E:\RTL_SecAudit\jobs'
$dir = Join-Path $jobs $Name
if (Test-Path -LiteralPath $dir) { throw "Job directory already exists: $dir" }
New-Item -ItemType Directory -Path $dir -Force | Out-Null
# -NoNewline + .Trim(): a trailing CR/LF would otherwise end up inside the bash command line
Set-Content -LiteralPath "$dir\command.txt" -Value $Command.Trim() -NoNewline
$runner = @"
`$ErrorActionPreference = 'Continue'
'Running' | Set-Content '$dir\STATE.txt'
`$cmd = (Get-Content -Raw '$dir\command.txt').Trim()
& wsl.exe -d Ubuntu -u nasir -- bash -lc "`$cmd > /mnt/e/RTL_SecAudit/jobs/$Name/output.log 2>&1"
if (`$LASTEXITCODE -eq 0) { 'Complete' | Set-Content '$dir\STATE.txt' } else { "Failed exit=`$LASTEXITCODE" | Set-Content '$dir\STATE.txt' }
"@
Set-Content -LiteralPath "$dir\runner.ps1" -Value $runner
$taskName = "SecAudit_$Name"
if (Get-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue) { throw "Task exists: $taskName" }
$argument = "-NoProfile -NonInteractive -ExecutionPolicy Bypass -File `"$dir\runner.ps1`""
$principal = New-ScheduledTaskPrincipal -UserId ($env:COMPUTERNAME + '\' + $env:USERNAME) -LogonType Interactive -RunLevel Limited
$settings = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Days 2) -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
$action = New-ScheduledTaskAction -Execute 'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe' -Argument $argument
Register-ScheduledTask -TaskName $taskName -Action $action -Principal $principal -Settings $settings | Out-Null
Start-ScheduledTask -TaskName $taskName
Start-Sleep -Seconds 3
Get-ScheduledTask -TaskName $taskName | Select-Object TaskName, State | Format-Table -HideTableHeaders | Out-String
