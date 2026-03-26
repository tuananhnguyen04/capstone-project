from rest_framework import serializers
from django.contrib.auth import get_user_model
from rest_framework.validators import UniqueValidator
from rest_framework.exceptions import ValidationError

User = get_user_model()

class CustomUserSerializer(serializers.ModelSerializer):
    display_avatar = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'full_name', 'first_name', 'last_name', 'role', 'avatar', 'avatar_url', 'display_avatar', 'created_at', 'updated_at')

    def get_display_avatar(self, obj):
        # Ưu tiên 1: Ảnh tự upload
        if obj.avatar:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.avatar.url)
            return obj.avatar.url
        # Ưu tiên 2: Ảnh Google
        if obj.avatar_url:
            return obj.avatar_url
        # Ưu tiên 3: Ảnh mặc định tự tạo theo tên
        name = obj.full_name or obj.username or 'User'
        return f"https://ui-avatars.com/api/?name={name}&background=random"

class RegisterSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(
        required=True,
        validators=[UniqueValidator(queryset=User.objects.all(), message="Email đã tồn tại.")]
    )
    password = serializers.CharField(write_only=True, required=True, min_length=6)
    fullName = serializers.CharField(write_only=True, required=False)

    class Meta:
        model = User
        fields = ('username', 'password', 'email', 'fullName', 'first_name', 'last_name', 'role')
        extra_kwargs = {
            'username': {'required': False},
            'first_name': {'required': False},
            'last_name': {'required': False},
            'role': {'required': False},
        }

    def create(self, validated_data):
        email = validated_data['email']
        username = validated_data.get('username')
        full_name = validated_data.get('fullName', '')
        
        first_name = validated_data.get('first_name', '')
        last_name = validated_data.get('last_name', '')

        # Tách chuỗi fullName thành first_name và last_name
        if full_name and not (first_name or last_name):
            parts = full_name.strip().split(' ', 1)
            last_name = parts[0]
            if len(parts) > 1:
                first_name = parts[1]
        
        if not username:
            username = email.split('@')[0]
            
        if User.objects.filter(username=username).exists():
            raise ValidationError({"username": ["Tên đăng nhập này đã tồn tại, vui lòng chọn tên khác."]})
                
        user = User.objects.create_user(
            username=username,
            email=email,
            password=validated_data['password'],
            first_name=first_name,
            last_name=last_name,
            full_name=full_name, 
            role=validated_data.get('role', 'student')
        )
        return user

class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField(required=True)
    password = serializers.CharField(required=True, write_only=True)