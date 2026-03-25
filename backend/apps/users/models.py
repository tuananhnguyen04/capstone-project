from django.contrib.auth.models import AbstractUser
from django.db import models

class CustomUser(AbstractUser):
    ROLE_CHOICES = (
        ('user', 'User'),
        ('admin', 'Admin'),
    )
    student_id = models.CharField(max_length=20, unique=True, null=True, blank=True)
    full_name = models.CharField(max_length=120)
    # email is inherited but needs to be unique in AbstractUser it already is, but we can enforce it
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='user')
    birth_year = models.SmallIntegerField(null=True, blank=True)
    grade = models.SmallIntegerField(null=True, blank=True) # TINYINT in SQL
    avatar_url = models.CharField(max_length=500, null=True, blank=True)
    # last_login_at -> inherited as last_login
    # is_active -> inherited
    deleted_at = models.DateTimeField(null=True, blank=True)
    
    # created_at, updated_at
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=['role', 'grade'], name='idx_role_grade'),
        ]

    def __str__(self):
        return f"{self.username} - {self.role}"
