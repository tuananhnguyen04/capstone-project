@echo off
setlocal enabledelayedexpansion

echo 🛠️  Dang thiet lap moi truong EduTutor...

echo 🐳 Dang khoi dong cac Docker containers...
docker compose up -d

echo ⏳ Dang cho Database san sang (khoang 20-30 giay)...
:wait_db
docker compose exec db mysqladmin ping -h localhost -u user -ppassword --silent
if !errorlevel! neq 0 (
    echo    ...Database dang khoi tao, vui long cho...
    timeout /t 5 >nul
    goto wait_db
)
echo ✅ Database da san sang!

echo 📦 Dang chay database migrations...
docker compose exec backend python manage.py migrate

echo 💾 Dang nap du lieu khoi tao (Mon hoc, Danh muc ^& Sach giao khoa)...
docker compose exec backend python scripts/init_data.py

echo 🔄 Dang dong bo cau truc sach giao khoa (Chapters/Lessons)...
docker compose exec backend python manage.py sync_textbooks

echo 🏰 Dang nap du lieu Dau truong ^& Cua hang...
docker compose exec backend python seed_arena.py

echo ✨ He thong da san sang! Truy cap http://localhost:4200 de bat dau.
pause
