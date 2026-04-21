import os
import django
import shutil
import sys
from pathlib import Path
from pypdf import PdfReader

# Thêm thư mục gốc vào hệ thống để tìm thấy 'config'
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.subjects.models import Subject, SubjectDocument

SOURCE_DIR = 'upload_pdfs'
# Thư mục media của Django
TARGET_DIR = os.path.join('media', 'books', 'pdfs')

# Bản đồ ánh xạ từ tên viết tắt sang tên đầy đủ trong Database
SUBJECT_MAP = {
    'Toan': 'Toán học',
    'Ly': 'Vật lý',
    'Hoa': 'Hóa học',
    'Su': 'Lịch sử',
    'Dia': 'Địa lý',
    'GDCD': 'Giáo dục công dân',
}

def import_textbooks():
    # Kiểm tra nguồn cấp file
    if os.path.exists(SOURCE_DIR):
        current_source = SOURCE_DIR
        print(f"📂 Sử dụng nguyên liệu từ: {SOURCE_DIR}")
    elif os.path.exists(TARGET_DIR):
        current_source = TARGET_DIR
        print(f"📂 SOURCE_DIR không thấy, sử dụng file có sẵn trong: {TARGET_DIR}")
    else:
        print(f"❌ Error: Không tìm thấy nguồn file PDF ({SOURCE_DIR} hoặc {TARGET_DIR}).")
        return

    if not os.path.exists(TARGET_DIR):
        os.makedirs(TARGET_DIR, exist_ok=True)
        print(f"📁 Đã tạo thư mục đích: {TARGET_DIR}")

    files = sorted(os.listdir(current_source))
    print(f"🔍 Tìm thấy {len(files)} tệp trong {current_source}")

    success_count = 0
    fail_count = 0
    skip_count = 0

    for filename in files:
        if not filename.lower().endswith('.pdf'):
            continue

        print(f"\n📄 Đang xử lý: {filename}...")
        
        try:
            # Phân tích tên file (VD: Toan_10_T1.pdf hoặc Ly_12.pdf)
            name_parts = filename.replace('.pdf', '').split('_')
            
            if len(name_parts) < 2:
                print(f"⚠️ Error: Định dạng tên file không đúng (cần ít nhất Subject_Grade).")
                fail_count += 1
                continue

            sub_key = name_parts[0]
            try:
                grade_level = int(name_parts[1])
            except ValueError:
                print(f"⚠️ Error: Khối lớp '{name_parts[1]}' không phải là số.")
                fail_count += 1
                continue
                
            part = name_parts[2] if len(name_parts) > 2 else ""

            # Lấy tên môn học đầy đủ
            full_subject_name = SUBJECT_MAP.get(sub_key)
            if not full_subject_name:
                print(f"⚠️ Error: Không tìm thấy ánh xạ cho viết tắt '{sub_key}'.")
                fail_count += 1
                continue

            # Tìm Model Subject tương ứng
            try:
                subject_obj = Subject.objects.get(name=full_subject_name, grade_level=grade_level)
            except Subject.DoesNotExist:
                print(f"⚠️ Error: Không tìm thấy môn '{full_subject_name}' - Lớp {grade_level} trong Database.")
                fail_count += 1
                continue

            # Xây dựng Tiêu đề tài liệu
            title = f"Sách giáo khoa {full_subject_name} Lớp {grade_level}"
            if part.upper() == "T1": title += " - Tập 1"
            elif part.upper() == "T2": title += " - Tập 2"
            elif part: title += f" - {part}"

            # Kiểm tra xem đã tồn tại chưa để tránh trùng lặp
            if SubjectDocument.objects.filter(subject=subject_obj, title=title).exists():
                print(f"ℹ️ Bỏ qua: '{title}' đã tồn tại trong hệ thống.")
                skip_count += 1
                continue

            # 1. Trích xuất nội dung văn bản (Content)
            print(f"   ⛏️ Đang trích xuất văn bản (có thể mất thời gian)...")
            reader = PdfReader(os.path.join(current_source, filename))
            full_text = ""
            for i, page in enumerate(reader.pages):
                text = page.extract_text()
                if text:
                    full_text += text + "\n"
                if (i + 1) % 20 == 0:
                    print(f"      - Đã xử lý {i + 1}/{len(reader.pages)} trang...")
            
            if not full_text.strip():
                print(f"   ⚠️ Cảnh báo: Không trích xuất được văn bản từ {filename}. Nội dung sẽ bị trống.")

            # 2. Sao chép file PDF vào thư mục Media của hệ thống (nếu cần)
            dest_path = os.path.join(TARGET_DIR, filename)
            if os.path.abspath(os.path.join(current_source, filename)) != os.path.abspath(dest_path):
                shutil.copy2(os.path.join(current_source, filename), dest_path)
                print(f"   🚚 Đã copy file tới media.")
            
            # Đường dẫn tương đối để lưu vào FileField của Django
            relative_pdf_path = f"books/pdfs/{filename}"

            # 3. Lưu vào Database
            SubjectDocument.objects.create(
                subject=subject_obj,
                title=title,
                content=full_text,
                pdf_file=relative_pdf_path
            )

            print(f"✅ Thành công: Đã nạp '{title}'.")
            success_count += 1

        except Exception as e:
            print(f"❌ Lỗi khi xử lý {filename}: {str(e)}")
            fail_count += 1

    print("\n" + "="*30)
    print("📋 TỔNG KẾT NHẬP LIỆU")
    print(f"Dự án: EduTutor AI")
    print(f"Tổng số tệp: {len(files)}")
    print(f"Thành công: {success_count}")
    print(f"Bỏ qua (đã có): {skip_count}")
    print(f"Thất bại: {fail_count}")
    print("="*30)

if __name__ == "__main__":
    import_textbooks()
