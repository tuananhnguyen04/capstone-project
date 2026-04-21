#!/bin/bash

echo "🛠️  Đang thiết lập môi trường EduTutor..."

# Chạy migrations
echo "📦 Đang chạy database migrations..."
docker compose exec backend python manage.py migrate

# Chạy nạp dữ liệu
echo "💾 Đang nạp dữ liệu khởi tạo (Môn học & Sách)..."
docker compose exec backend python scripts/init_data.py

echo "✨ Hệ thống đã sẵn sàng!"
