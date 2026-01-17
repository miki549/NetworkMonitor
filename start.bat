@echo off
echo ========================================
echo   Network Monitor Alkalmazas Inditasa
echo ========================================
echo.

REM Ellenorizzuk, hogy telepitve van-e a Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [HIBA] Python nincs telepitve vagy nem talalhato a PATH-ban!
    echo Kerem telepitse a Python 3.8+ verziot: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [OK] Python telepitve van
echo.

REM Ellenorizzuk a fuggosegeket
echo Fuggosegek ellenorzese...
pip show flask >nul 2>&1
if %errorlevel% neq 0 (
    echo [INFO] Fuggosegek meg nincsenek telepitve
    echo [INFO] Telepites folyamatban...
    pip install -r requirements.txt
    if %errorlevel% neq 0 (
        echo [HIBA] Fuggosegek telepitese sikertelen!
        pause
        exit /b 1
    )
    echo [OK] Fuggosegek telepitve
) else (
    echo [OK] Fuggosegek mar telepitve vannak
)

echo.
echo ========================================
echo   Alkalmazas inditasa...
echo ========================================
echo.
echo URL: http://localhost:5000
echo Bongeszo automatikusan megnyilik...
echo.
echo A leallitashoz nyomj CTRL+C -t
echo.

REM Alkalmazas inditasa (a bongeszo automatikusan megnyilik)
python app.py

pause
