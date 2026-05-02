@echo off
setlocal enabledelayedexpansion

echo 🛠️  Dang thiet lap moi truong EduTutor...

:: 1. Kiem tra Docker Compose (Ho tro ca docker compose và docker-compose)
set DOCKER_CMD=docker compose
%DOCKER_CMD% version >nul 2>&1
if !errorlevel! neq 0 (
    set DOCKER_CMD=docker-compose
    %DOCKER_CMD% version >nul 2>&1
    if !errorlevel! neq 0 (
        echo ❌ Loi: Khong tim thay Docker Compose. Vui long cai dat Docker Desktop.
        pause
        exit /b
    )
)

echo 🐳 Dang su dung: %DOCKER_CMD%
echo 🐳 Dang khoi dong cac Docker containers...
%DOCKER_CMD% up -d

:: 2. Kiem tra container backend co dang chay khong
echo 🔍 Dang kiem tra trang thai Backend...
timeout /t 5 >nul
%DOCKER_CMD% ps --filter "status=running" | findstr "backend" >nul
if !errorlevel! neq 0 (
    echo ❌ Loi: Container Backend khong khoi dong duoc. 
    echo Vui long kiem tra 'docker logs edututor_backend' de xem chi tiet loi.
    pause
    exit /b
)

echo ⏳ Dang cho Database san sang (khoang 20-30 giay)...
:wait_db
:: Kiem tra mysql san sang nhan ket noi (Dung thong tin mac dinh)
%DOCKER_CMD% exec db mysqladmin ping -h localhost -u user -ppassword --silent >nul 2>&1
if !errorlevel! neq 0 (
    echo    ...Database dang khoi tao, vui long cho...
    timeout /t 5 >nul
    goto wait_db
)
echo ✅ Database da san sang!

echo 📦 Dang chay database migrations...
%DOCKER_CMD% exec backend python manage.py migrate

echo 💾 Dang nap du lieu khoi tao (Mon hoc, Danh muc ^& Sach giao khoa)...
%DOCKER_CMD% exec backend python scripts/init_data.py

echo 🔄 Dang dong bo cau truc sach giao khoa (Chapters/Lessons)...
%DOCKER_CMD% exec backend python manage.py sync_textbooks

echo 🏰 Dang nap du lieu Dau truong ^& Cua hang...
%DOCKER_CMD% exec backend python seed_arena.py

echo ✨ He thong da san sang! Truy cap http://localhost:4200 de bat dau.
pause
