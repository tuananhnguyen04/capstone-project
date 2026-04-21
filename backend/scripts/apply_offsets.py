from apps.subjects.models import Subject

# Results from bulk_calibrate_pdfs.py (with manual correction for Ly_12 based on user feedback)
calibration_map = {
    # Format: { SubjectName_Grade: Offset }
    "Địa lý_10": 6,
    "Địa lý_11": 3,
    "Địa lý_12": 5,
    "Giáo dục Kinh tế và Pháp luật_10": 5,
    "Giáo dục Kinh tế và Pháp luật_11": 8,
    "Giáo dục Kinh tế và Pháp luật_12": 4,
    "Hóa học_10": 2,
    "Hóa học_11": 2,
    "Hóa học_12": 3,
    "Lịch sử_10": 4,
    "Lịch sử_11": 4,
    "Lịch sử_12": 5,
    "Vật lý_10": 3,
    "Vật lý_11": 4,
    "Vật lý_12": 2, # Manually calibrated with user
    # Toan usually has different structure, but we'll apply what we found if we had it
}

def bulk_update():
    print("🚀 Starting bulk offset update...")
    for key, offset in calibration_map.items():
        name, grade = key.split("_")
        updated = Subject.objects.filter(name=name, grade_level=int(grade)).update(page_offset=offset)
        if updated:
            print(f"✅ Updated {name} {grade} -> Offset {offset}")
        else:
            print(f"⚠️ Subject {name} {grade} not found in DB")
    print("✨ Bulk update completed!")

if __name__ == "__main__":
    bulk_update()
