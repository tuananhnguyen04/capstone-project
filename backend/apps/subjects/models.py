from django.db import models

class Subject(models.Model):
    code = models.CharField(max_length=20, unique=True)
    name_en = models.CharField(max_length=100)
    name_vi = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    icon_url = models.CharField(max_length=500, blank=True, null=True)
    is_active = models.BooleanField(default=True)
    sort_order = models.SmallIntegerField(default=0) # TINYINT in SQL

    class Meta:
        db_table = 'subjects'

    def __str__(self):
        return f"{self.code} - {self.name_en}"
