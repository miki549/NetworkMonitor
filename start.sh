#!/bin/bash

echo "========================================"
echo "  Network Monitor Alkalmazás Indítása"
echo "========================================"
echo ""

# Ellenőrizzük, hogy telepítve van-e a Python
if ! command -v python3 &> /dev/null
then
    echo "[HIBA] Python nincs telepítve!"
    echo "Kérem telepítse a Python 3.8+ verziót"
    exit 1
fi

echo "[OK] Python telepítve van"
echo ""

# Ellenőrizzük a függőségeket
echo "Függőségek ellenőrzése..."
if ! python3 -c "import flask" &> /dev/null
then
    echo "[INFO] Függőségek még nincsenek telepítve"
    echo "[INFO] Telepítés folyamatban..."
    pip3 install -r requirements.txt
    if [ $? -ne 0 ]; then
        echo "[HIBA] Függőségek telepítése sikertelen!"
        exit 1
    fi
    echo "[OK] Függőségek telepítve"
else
    echo "[OK] Függőségek már telepítve vannak"
fi

echo ""
echo "========================================"
echo "  Alkalmazás indítása..."
echo "========================================"
echo ""
echo "URL: http://localhost:5000"
echo "Böngésző automatikusan megnyílik..."
echo ""
echo "A leállításhoz nyomj CTRL+C -t"
echo ""

# Alkalmazás indítása (a böngésző automatikusan megnyílik)
python3 app.py
