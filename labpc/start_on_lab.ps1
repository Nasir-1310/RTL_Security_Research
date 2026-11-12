# Run ON THE LAB PC (Windows PowerShell), from the unpacked bundle folder, e.g. E:\RTL_SecAudit.
# Starts labpc/run_lab.sh inside WSL as a one-shot scheduled task, so it keeps running after you log out
# or close the SSH/remote session. Follows the same pattern as the RTLCodeGen lab jobs.
#
#   powershell -ExecutionPolicy Bypass -File labpc\start_on_lab.ps1 [-Distro Ubuntu] [-WslUser nasir] [-Model <hf id>] [-Model2 <hf id or path>]
param(
    [string]$Distro = 'Ubuntu',
    [string]$WslUser = 'nasir',
    [string]$Model = '',
    [string]$Model2 = ''
)
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$drive = $root.Substring(0, 1).ToLower()
$wslRoot = '/mnt/' + $drive + $root.Substring(2).Replace('\', '/')
$envs = @()
if ($Model)  { $envs += "MODEL='$Model'" }
if ($Model2) { $envs += "MODEL2='$Model2'" }
$bash = "cd '$wslRoot' && " + ($envs -join ' ') + " bash labpc/run_lab.sh"
$taskName = 'SecAudit_LabRun'
if (Get-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue) {
    throw "Scheduled task $taskName already exists. Remove it first: Unregister-ScheduledTask -TaskName $taskName -Confirm:`$false"
}
New-Item -ItemType Directory -Force -Path (Join-Path $root 'results') | Out-Null
$cmdFile = Join-Path $root 'results\lab_command.txt'
Set-Content -LiteralPath $cmdFile -Value $bash
$argument = "-NoProfile -NonInteractive -ExecutionPolicy Bypass -Command `"& wsl.exe -d $Distro -u $WslUser -- bash -lc (Get-Content -Raw '$cmdFile').Trim()`""
$principal = New-ScheduledTaskPrincipal -UserId ($env:COMPUTERNAME + '\' + $env:USERNAME) -LogonType Interactive -RunLevel Limited
$settings = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Days 3) -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
$action = New-ScheduledTaskAction -Execute 'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe' -Argument $argument
Register-ScheduledTask -TaskName $taskName -Action $action -Principal $principal -Settings $settings | Out-Null
Start-ScheduledTask -TaskName $taskName
Write-Output "Started. Progress log: $root\results\lab_run.log"
