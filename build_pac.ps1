try {
    [Console]::OutputEncoding = [System.Text.Encoding]::UTF8
    [Console]::InputEncoding = [System.Text.Encoding]::UTF8
    $OutputEncoding = [System.Text.Encoding]::UTF8
    chcp 65001

    Set-Location -Path $PSScriptRoot

    if (Test-Path -Path ".\proxy.pac" -PathType Leaf) {
        Remove-Item -Path ".\proxy.pac" -Force
    }

    $domains = Get-Content ".\tt.txt" -ErrorAction Stop | ForEach-Object { $_.Trim() } | Where-Object { $_ -ne "" }
    $jsArrayItems = ($domains | ForEach-Object { '"' + $_ + '"' }) -join ",`n        "

    $pacContent = @"
function FindProxyForURL(url, host) {
    var torDomains = [
        $jsArrayItems
    ];
    for (var i = 0; i < torDomains.length; i++) {
        var domain = torDomains[i];
        if (host === domain || dnsDomainIs(host, "." + domain)) {
            return "PROXY 127.0.0.1:8118";
        }
    }
    return "DIRECT";
}
"@

    $pacContent | Out-File -FilePath ".\proxy.pac" -Encoding ASCII
}