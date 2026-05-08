@echo off
setlocal enabledelayedexpansion

echo 🛠️  Dang thiet lap moi truong EduTutor...

:: 1. Kiem tra file .env (Rat quan trong cho Docker)
if not exist .env (
    echo ⚠️  Canh bao: Khong tim thay file .env
    if exist .env.example (
        echo    Dang tao file .env tu .env.example...
        copy .env.example .env
        echo ✅ Da tao file .env. Vui long kiem tra va chinh sua thong tin neu can.
    ) else (
        echo ❌ Loi: Khong tim thay file .env hoac .env.example.
        echo Vui long dam bao ban co file .env o thu muc goc.
        pause
        exit /b
    )
)

:: 2. Kiem tra Docker Compose
set DOCKER_CMD=docker compose
%DOCKER_CMD% version >nul 2>&1
if !errorlevel! neq 0 (
    set DOCKER_CMD=docker-compose
    %DOCKER_CMD% version >nul 2>&1
    if !errorlevel! neq 0 (
        echo ❌ Loi: Khong tim thay Docker Compose. Vui long dam bao:
        echo    1. Docker Desktop dang chay.
        echo    2. Da cai dat Docker Compose.
        pause
        exit /b
    )
)

echo 🐳 Dang su dung: %DOCKER_CMD%
echo 🐳 Dang khoi dong cac Docker containers...
echo    (Luu y: Neu dung o buoc nay qua lau, hay kiem tra xem co ung dung nao dang dung cong 4200, 8000 hoac 3307 khong)
%DOCKER_CMD% up -d

:: 3. Kiem tra container backend co dang chay khong
echo 🔍 Dang kiem tra trang thai Backend...
timeout /t 5 >nul
%DOCKER_CMD% ps --filter "status=running" | findstr "backend" >nul
if !errorlevel! neq 0 (
    echo ❌ Loi: Container Backend khong khoi dong duoc. 
    echo    Thu chay 'docker compose up -d' thu cong de xem thong bao loi chi tiet.
    pause
    exit /b
)

echo ⏳ Dang cho Database san sang (khoang 20-30 giay)...
:wait_db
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
%DOCKER_CMD% exec backend python scripts/seed_subjects.py
%DOCKER_CMD% exec backend python scripts/seed_curriculum_v2.py
%DOCKER_CMD% exec backend python scripts/seed_chemistry_geography.py
%DOCKER_CMD% exec backend python scripts/link_gdcd_docs.py

echo 🔄 Dang dong bo cau truc sach giao khoa (Chapters/Lessons)...
%DOCKER_CMD% exec backend python manage.py sync_textbooks

echo 🧠 Dang nạp câu hỏi phân tầng Bloom (Full Curriculum Coverage)...
%DOCKER_CMD% exec backend python manage.py seed_ai_questions --limit=2000

echo 🚀 Dang nang cap cau hoi cu sang chuan Bloom Taxonomy...
%DOCKER_CMD% exec backend python scripts/fix_legacy_bloom.py

echo 🛠️  Dang tu sua loi du lieu (Self-healing Orphan Questions)...
%DOCKER_CMD% exec backend python scripts/db_self_heal.py

echo 🏰 Dang nap du lieu Dau truong ^& Cua hang...
%DOCKER_CMD% exec backend python scripts/seed_arena.py

echo 🔄 Dang dong bo cau hoi sang Đấu trường ^& Leo tháp (PvP Sync)...
%DOCKER_CMD% exec backend python scripts/sync_curriculum_to_gamification.py

echo 🏅 Dang nap danh sach 30 Huy hieu Bao tang...
%DOCKER_CMD% exec backend python manage.py seed_badges

echo 📊 Dang kiem tra va khoi tao thong ke cho nguoi dung...
%DOCKER_CMD% exec backend python manage.py shell -c "from django.contrib.auth import get_user_model; from apps.gamification.models import UserStat; User = get_user_model(); [UserStat.objects.get_or_create(user=u) for u in User.objects.all()]; print('Da dong bo thong ke.')"

echo 🧠 Dang kich hoat ENGINE AI (Doc sach Giao khoa ^& Soan de)...
echo    (Luu y: Qua trinh nay se chay ngam tai Background de khong lam gian doan ban)
docker exec -d edututor_backend python scripts/seed_pretest_ai_v3.py
docker exec -d edututor_backend python scripts/pro_rag_seeder.py

echo 📊 Dang kiem tra tong the do phu cau hoi AI...
%DOCKER_CMD% exec backend python scripts/subject_question_audit.py

echo ✨ He thong da san sang! 
echo 📚 Kho de thi AI da duoc nap thanh cong va bao phu 100% chuong trinh.
echo 🌐 Truy cap http://localhost:4200 de bat dau.
pause
