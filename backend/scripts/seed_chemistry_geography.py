import os
import django
import sys

# Setup Django environment
sys.path.append('/app')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.subjects.models import Subject
from apps.curriculum.models import Chapter, Lesson

# Curriculum Data
DATA = {
    'Hóa học': {
        10: [
            {'title': 'Chương 1: Cấu tạo nguyên tử', 'lessons': ['Thành phần của nguyên tử', 'Nguyên tố hóa học', 'Cấu trúc lớp vỏ electron nguyên tử']},
            {'title': 'Chương 2: Bảng tuần hoàn các nguyên tố hóa học', 'lessons': ['Cấu tạo bảng tuần hoàn', 'Xu hướng biến đổi một số tính chất', 'Định luật tuần hoàn']},
            {'title': 'Chương 3: Liên kết hóa học', 'lessons': ['Quy tắc octet', 'Liên kết ion', 'Liên kết cộng hóa trị', 'Liên kết hydrogen']},
            {'title': 'Chương 4: Phản ứng oxi hóa - khử', 'lessons': ['Phản ứng oxi hóa - khử', 'Thực hành phản ứng oxi hóa - khử']},
        ],
        11: [
            {'title': 'Chương 1: Sự điện li', 'lessons': ['Sự điện li', 'Axit, bazơ và muối', 'Sự điện li của nước. pH', 'Phản ứng trao đổi ion']},
            {'title': 'Chương 2: Nitrogen và Sulfur', 'lessons': ['Nitrogen', 'Ammonia và muối ammonium', 'Sulfur và Sulfur dioxide', 'Sulfuric acid']},
            {'title': 'Chương 3: Đại cương hóa học hữu cơ', 'lessons': ['Hợp chất hữu cơ và hóa học hữu cơ', 'Phương pháp tách biệt và tinh chế', 'Công thức phân tử', 'Cấu trúc phân tử']},
            {'title': 'Chương 4: Hydrocarbon', 'lessons': ['Alkane', 'Alkene và Alkyne', 'Arene']},
        ],
        12: [
            {'title': 'Chương 1: Este - Lipit', 'lessons': ['Este', 'Lipit', 'Xà phòng và chất giặt rửa tổng hợp']},
            {'title': 'Chương 2: Cacbohiđrat', 'lessons': ['Glucozơ', 'Saccarozơ, Tinh bột và Xenlulozơ']},
            {'title': 'Chương 3: Amin, Amino Axit và Protein', 'lessons': ['Amin', 'Amino axit', 'Peptit và Protein']},
            {'title': 'Chương 4: Polime và Vật liệu Polime', 'lessons': ['Đại cương về polime', 'Vật liệu polime']},
        ]
    },
    'Địa lý': {
        10: [
            {'title': 'Chương 1: Vũ trụ và Hệ mặt trời', 'lessons': ['Vũ trụ, Hệ mặt trời và Trái đất', 'Hệ quả chuyển động tự quay', 'Hệ quả chuyển động quanh Mặt trời']},
            {'title': 'Chương 2: Thạch quyển', 'lessons': ['Cấu tạo Trái đất', 'Tác động của nội lực', 'Tác động của ngoại lực']},
            {'title': 'Chương 3: Khí quyển', 'lessons': ['Khí quyển, sự phân bố nhiệt độ', 'Sự phân bố khí áp và gió', 'Ngưng đọng hơi nước và Mưa']},
            {'title': 'Chương 4: Thủy quyển và Sinh quyển', 'lessons': ['Thủy quyển. Một số nhân tố ảnh hưởng tới chế độ nước sông', 'Sinh quyển']},
        ],
        11: [
            {'title': 'Chương 1: Sự tương phản về trình độ phát triển KT-XH', 'lessons': ['Sự tương phản về trình độ phát triển KT-XH', 'Xu hướng toàn cầu hóa', 'Một số vấn đề mang tính toàn cầu']},
            {'title': 'Chương 2: Địa lý khu vực và quốc gia', 'lessons': ['Hợp chủng quốc Hoa Kỳ (Phần 1)', 'Hợp chủng quốc Hoa Kỳ (Phần 2)', 'Liên minh Châu Âu (EU)', 'Cộng hòa nhân dân Trung Hoa', 'Nhật Bản']},
        ],
        12: [
            {'title': 'Chương 1: Địa lý Tự nhiên Việt Nam', 'lessons': ['Vị trí địa lý và phạm vi lãnh thổ', 'Lịch sử hình thành và phát triển lãnh thổ', 'Đất nước nhiều đồi núi', 'Thiên nhiên chịu ảnh hưởng sâu sắc của biển']},
            {'title': 'Chương 2: Địa lý Dân cư', 'lessons': ['Đặc điểm dân số và phân bố dân cư', 'Lao động và việc làm', 'Đô thị hóa']},
            {'title': 'Chương 3: Địa lý Kinh tế', 'lessons': ['Chuyển dịch cơ cấu kinh tế', 'Vấn đề phát triển nông nghiệp', 'Vấn đề phát triển công nghiệp', 'Vấn đề phát triển dịch vụ']},
        ]
    }
}

def seed_data():
    for subject_name, grades in DATA.items():
        for grade, chapters_data in grades.items():
            # Find subject
            subjects = Subject.objects.filter(name=subject_name, grade_level=grade)
            if not subjects.exists():
                print(f"Bỏ qua {subject_name} Lớp {grade} vì không tìm thấy Subject này trong DB.")
                continue
            
            subject = subjects.first()
            print(f"\nĐang nạp dữ liệu cho môn: {subject_name} - Lớp {grade} (ID: {subject.id})")
            
            # Start seeding
            for ch_idx, chapter_data in enumerate(chapters_data):
                ch_title = chapter_data['title']
                
                chapter, ch_created = Chapter.objects.get_or_create(
                    subject=subject,
                    title=ch_title,
                    defaults={'order_num': ch_idx + 1, 'description': f"Nội dung trọng tâm: {ch_title}"}
                )
                
                if ch_created:
                    print(f"  + Tạo mới Chương: {ch_title}")
                else:
                    print(f"  ~ Đã tồn tại Chương: {ch_title}")
                
                for les_idx, les_title in enumerate(chapter_data['lessons']):
                    lesson, ls_created = Lesson.objects.get_or_create(
                        chapter=chapter,
                        title=les_title,
                        defaults={'order_num': les_idx + 1, 'content': f"Nội dung bài học: {les_title}"}
                    )
                    
                    if ls_created:
                        print(f"    - Tạo mới Bài học: {les_title}")

if __name__ == "__main__":
    print("Bắt đầu nạp dữ liệu Địa lý và Hóa học...")
    seed_data()
    print("Nạp dữ liệu hoàn tất!")
