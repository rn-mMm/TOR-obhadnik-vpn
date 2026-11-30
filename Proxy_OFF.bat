@echo off
powershell -Command "$k='HKCU:\Software\Microsoft\Windows\CurrentVersion\Internet Settings\Connections'; $v=(Get-ItemProperty $k).DefaultConnectionSettings; $v[8] = $v[8] -band (-bnot 4); Set-ItemProperty $k -Name DefaultConnectionSettings -Value $v"
REG ADD "HKCU\Software\Microsoft\Windows\CurrentVersion\Internet Settings" /v ProxyEnable /t REG_DWORD /d 0 /f
ie4uinit.exe -show
exit