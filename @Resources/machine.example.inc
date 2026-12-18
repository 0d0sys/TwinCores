[Variables]
; machine.example.inc - copy this file to machine.inc and edit the
; values for YOUR machine. machine.inc is gitignored and read by
; every skin via variables.inc. Without it the suite still renders,
; but launch buttons, the theme switcher and weather location need
; these set.

; Python - used by the theme switcher and the canvas bridge launcher.
; pythonw.exe (windowless) is preferred.
Python=C:\Path\To\pythonw.exe

; Program launch paths (locked roles: PRIMARY = your AI workspace,
; SECONDARY = your browser)
PrimaryPath=C:\Path\To\Your\AI\Workspace.exe
SecondaryPath=C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe
SpotifyPath=C:\Users\YOU\AppData\Roaming\Spotify\Spotify.exe
ProtonVPNPath=C:\Program Files\Proton\VPN\ProtonVPN.Launcher.exe

; Comms app rows (any machine-local launchers you want in those slots)
App11Path=C:\Path\To\Telegram.exe
App20Path=C:\Path\To\App.exe

; Weather location (Open-Meteo, no API key)
WeatherLat=40.7128
WeatherLon=-74.0060
WeatherLabel=Your City
