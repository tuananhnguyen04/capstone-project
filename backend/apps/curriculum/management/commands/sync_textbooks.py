import os
import requests
from django.core.management.base import BaseCommand
from apps.subjects.models import Subject, SubjectDocument
from apps.curriculum.models import Chapter, Lesson
from django.conf import settings

def get_ai_service_url():
    """Tự động xác định URL của AI Service: edututor_ai (trong Docker) hoặc localhost (ngoài Docker)"""
    urls = ["http://edututor_ai:8001/api/v1/extract-toc", "http://localhost:8001/api/v1/extract-toc"]
    for url in urls:
        try:
            # Gửi một head request hoặc test nhỏ để check xem có sống không
            requests.get(url.replace("/api/v1/extract-toc", "/"), timeout=1)
            return url
        except:
            continue
    return urls[0] # Default

AI_SERVICE_URL = get_ai_service_url()

class Command(BaseCommand):
    help = 'Trích xuất Mục lục (TOC) từ File PDF và đồng bộ vào DB (Chapter/Lesson)'

    def add_arguments(self, parser):
        parser.add_argument('--subject_id', type=int, help='Chỉ định ID môn học cụ thể để đồng bộ')

    def handle(self, *args, **options):
        subject_id = options.get('subject_id')
        
        if subject_id:
            docs = SubjectDocument.objects.filter(subject_id=subject_id)
        else:
            docs = SubjectDocument.objects.all()

        cleared_subjects = set()

        for doc in docs:
            if not doc.pdf_file:
                self.stdout.write(self.style.WARNING(f"Bỏ qua {doc.title} - Không có file PDF"))
                continue
            
            # Xây dựng đường dẫn file nội bộ (container)
            pdf_path = os.path.join(settings.MEDIA_ROOT, str(doc.pdf_file))
            if not os.path.exists(pdf_path):
                self.stdout.write(self.style.ERROR(f"File không tồn tại: {pdf_path}"))
                continue

            self.stdout.write(self.style.SUCCESS(f"\n🔄 Đang xử lý: {doc.title} ({pdf_path})"))

            # Gửi đường dẫn file nội bộ cho AI Service (đã được mount volume)
            payload = {"pdf_path": f"/app/media/{str(doc.pdf_file)}"}
            headers = {"X-AI-Service-Key": settings.AI_SERVICE_KEY}
            try:
                response = requests.post(AI_SERVICE_URL, json=payload, headers=headers, timeout=300)
                if response.status_code == 200:
                    data = response.json()
                    chapters_data = data.get('chapters', [])
                    
                    if not chapters_data:
                        self.stdout.write(self.style.WARNING(f"AI không tìm thấy cấu trúc cho sách {doc.title}"))
                        continue

                    # Chỉ xóa dữ liệu cũ MỘT LẦN duy nhất cho mỗi môn học trong đợt sync này
                    should_clear = doc.subject.id not in cleared_subjects
                    if should_clear:
                        cleared_subjects.add(doc.subject.id)
                    
                    self.sync_to_db(doc.subject, chapters_data, clear=should_clear)
                else:
                    self.stdout.write(self.style.ERROR(f"Lỗi từ AI Service: {response.text}"))
            except requests.exceptions.RequestException as e:
                self.stdout.write(self.style.ERROR(f"Lỗi kết nối AI Service: {e}"))

    def sync_to_db(self, subject, chapters_data, clear=True):
        if clear:
            Chapter.objects.filter(subject=subject).delete()
            self.stdout.write(f"Vừa xoá dữ liệu cũ của {subject.name} Lớp {subject.grade_level}. Đang lưu mới...")
        else:
            self.stdout.write(f"Đang thêm chương mới vào {subject.name} Lớp {subject.grade_level} (không xóa chương từ tập trước)...")

        
        for c_idx, chap_info in enumerate(chapters_data):
            ch_title = chap_info.get('chapter_title', f"Chương {c_idx+1}")
            chapter = Chapter.objects.create(
                subject=subject,
                title=ch_title,
                order_num=c_idx + 1
            )
            
            lessons_info = chap_info.get('lessons', [])
            for l_idx, lesson_info in enumerate(lessons_info):
                l_title = lesson_info.get('lesson_title', f"Bài {l_idx+1}")
                page_start = lesson_info.get('page_start', 0)
                
                # Lưu thông tin page_start vào header/description vì model cần metadata
                content_metadata = f"[PAGE_START:{page_start}]"
                
                Lesson.objects.create(
                    chapter=chapter,
                    title=l_title,
                    order_num=l_idx + 1,
                    content=content_metadata
                )
        
        self.stdout.write(self.style.SUCCESS(f"✅ Đã lưu xong {len(chapters_data)} chương cho {subject.name}!"))
