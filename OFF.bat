@echo off
reg add "HKCU\Software\Microsoft\Windows\CurrentVersion\Internet Settings\Connections" /v DefaultConnectionSettings /t REG_BINARY /d 4600000002000000010000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000 /f
reg delete "HKCU\Software\Microsoft\Windows\CurrentVersion\Internet Settings" /v AutoConfigURL /f
ie4uinit.exe -show
exit