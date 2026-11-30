@echo off
set "rel_path=proxy.pac"

for %%I in ("%rel_path%") do set "abs_path=%%~fI"
set "pac_url=file:///%abs_path:\=/%"

reg add "HKCU\Software\Microsoft\Windows\CurrentVersion\Internet Settings\Connections" /v DefaultConnectionSettings /t REG_BINARY /d 4600000001000000050000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000 /f

REG ADD "HKCU\Software\Microsoft\Windows\CurrentVersion\Internet Settings" /v AutoConfigURL /t REG_SZ /d "%pac_url%" /f
ie4uinit.exe -show
exit
