@echo off
REG ADD "HKCU\Software\Microsoft\Windows\CurrentVersion\Internet Settings" /v ProxyServer /t REG_SZ /d "127.0.0.1:10808" /f
REG ADD "HKCU\Software\Microsoft\Windows\CurrentVersion\Internet Settings" /v ProxyEnable /t REG_DWORD /d 1 /f
REM set http_proxy=socks5h://127.0.0.1:9050
REM set https_proxy=socks5h://127.0.0.1:9050

ie4uinit.exe -show
exit
