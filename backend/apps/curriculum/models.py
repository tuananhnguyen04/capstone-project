from django.db import models
from apps.subjects.models import Subject

class Chapter(models.Model):
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='chapters')
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    order_num = models.IntegerField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'chapters'

    def __str__(self):
        return f"{self.subject.name} - {self.title}"

class Lesson(models.Model):
    chapter = models.ForeignKey(Chapter, on_delete=models.CASCADE, related_name='lessons')
    title = models.CharField(max_length=255)
    content = models.TextField(blank=True, null=True)
    order_num = models.IntegerField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'lessons'

    def __str__(self):
        return f"{self.chapter.title} - {self.title}"

class Topic(models.Model):
    """Các phần nhỏ/mục trong một bài học lớn."""
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='topics')
    title = models.CharField(max_length=255)
    content = models.TextField(blank=True, null=True, help_text="Nội dung lý thuyết của mục này")
    order_num = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'topics'

    def __str__(self):
        return f"{self.lesson.title} -> {self.title}"

class ContentChunk(models.Model):
    """Lưu trữ văn bản thô được trích xuất từ sách để phục vụ RAG."""
    topic = models.ForeignKey(Topic, on_delete=models.CASCADE, related_name='chunks')
    raw_content = models.TextField()
    page_number = models.IntegerField(null=True, blank=True)
    chunk_index = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'content_chunks'
        ordering = ['chunk_index']

    def __str__(self):
        return f"Chunk {self.chunk_index} of {self.topic.title}"
