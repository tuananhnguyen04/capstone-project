@echo off
echo 🛠️  Dang thiet lap moi truong EduTutor...

echo 📦 Dang chay database migrations...
docker compose exec backend python manage.py migrate

echo 💾 Dang nap du lieu khoi tao (Mon hoc ^& Danh muc)...
docker compose exec backend python scripts/init_data.py

echo 📄 Dang trich xuat va nap noi dung Sach giao khoa (RAG)...
docker compose exec backend python scripts/import_textbooks.py

echo ✨ He thong da san sang!
pause
