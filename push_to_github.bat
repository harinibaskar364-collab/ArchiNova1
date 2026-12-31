@echo off
title Push ArchiNova to GitHub
echo ========================================================
echo ArchiNova — Push Project to Your GitHub Repository
echo ========================================================
echo.
set /p REPO_URL="Paste your GitHub repository URL (e.g. https://github.com/your-username/archinova.git): "

if "%REPO_URL%"=="" (
    echo [ERROR] No URL provided. Please run the script again and paste your GitHub repository URL.
    pause
    exit /b 1
)

echo.
echo [*] Setting remote origin...
"C:\Users\HARINIBASKAR\tools\git\cmd\git.exe" remote remove origin 2>nul
"C:\Users\HARINIBASKAR\tools\git\cmd\git.exe" remote add origin %REPO_URL%

echo [*] Pushing branch 'main' to GitHub...
"C:\Users\HARINIBASKAR\tools\git\cmd\git.exe" push -u origin main

if %ERRORLEVEL% equ 0 (
    echo.
    echo ========================================================
    echo [SUCCESS] Your ArchiNova project is now live on GitHub!
    echo Next Step: Go to https://render.com, click "New +" -> "Blueprint",
    echo select your repository, and click "Apply".
    echo ========================================================
) else (
    echo.
    echo [!] Push failed. Please check your GitHub login or token permissions.
)
echo.
pause
