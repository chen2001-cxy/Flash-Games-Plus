@echo off
chcp 65001 >nul
cd /d "%~dp0"
"%WINDIR%\Microsoft.NET\Framework\v4.0.30319\csc.exe" /nologo /target:winexe /optimize+ /reference:System.Web.Extensions.dll /out:"%~dp0游戏大厅.exe" Lobby.cs
