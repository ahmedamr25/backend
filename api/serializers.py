from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Baby, Measurement, Vaccination, Appointment, Milestone, FeedingLog, NutritionalGuide
from django.utils import timezone
from datetime import date
from django.contrib.auth.password_validation import validate_password
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    email = serializers.EmailField(required=True)
    username = serializers.CharField(required=False)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password', 'first_name', 'last_name']
        read_only_fields = ['id']
    
    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("A user with this email already exists.")
        return value

    def validate_password(self, value):
        validate_password(value)
        return value

    def create(self, validated_data):
        if not validated_data.get("username"):
            validated_data["username"] = validated_data["email"]
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password'],
            first_name=validated_data.get('first_name', ''),
            last_name=validated_data.get('last_name', '')
        )
        return user

class BabySerializer(serializers.ModelSerializer):
    age_in_months = serializers.SerializerMethodField(read_only=True)
    class Meta:
        model = Baby
        fields = '__all__'
        read_only_fields = ('user', 'created_at', 'updated_at','age_in_months')

    def get_age_in_months(self, obj):
        today = date.today()
        delta = (today.year - obj.birth_date.year) * 12 + (today.month - obj.birth_date.month)
        return delta if delta >= 0 else 0

    def validate_birth_date(self, value):
        if value > date.today():
            raise serializers.ValidationError("Birth date cannot be in the future.")
        return value

    def create(self, validated_data):
        baby = super().create(validated_data)
        
        # Auto-generate vaccinations based on schedule
        from .models import VaccineSchedule, Vaccination
        from dateutil.relativedelta import relativedelta

        schedule = VaccineSchedule.objects.all()
        vaccinations = []
        for item in schedule:
            scheduled_date = baby.birth_date + relativedelta(months=item.recommended_age_months)
            vaccinations.append(Vaccination(
                baby=baby,
                vaccine_name=item.vaccine_name,
                scheduled_date=scheduled_date,
                notes=item.description,
                status='scheduled'
            ))
        
        if vaccinations:
            Vaccination.objects.bulk_create(vaccinations)
            
        return baby

class MeasurementSerializer(serializers.ModelSerializer):
    class Meta:
        model = Measurement
        fields = '__all__'
        read_only_fields = ('created_at', 'updated_at')

    def validate_weight(self, value):
        if value is not None and value <= 0:
            raise serializers.ValidationError("Weight must be positive.")
        return value

    def validate_height(self, value):
        if value is not None and value <= 0:
            raise serializers.ValidationError("Height must be positive.")
        return value

    def validate_head_circumference(self, value):
        if value is not None and value <= 0:
            raise serializers.ValidationError("Head circumference must be positive.")
        return value

class VaccinationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vaccination
        fields = '__all__'
        read_only_fields = ('created_at', 'updated_at')

class AppointmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Appointment
        fields = '__all__'
        read_only_fields = ('created_at', 'updated_at')

class MilestoneSerializer(serializers.ModelSerializer):
    class Meta:
        model = Milestone
        fields = '__all__'
        read_only_fields = ('created_at',)

class FeedingLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = FeedingLog
        fields = '__all__'
        read_only_fields = ('created_at',)

class NutritionalGuideSerializer(serializers.ModelSerializer):
    class Meta:
        model = NutritionalGuide
        fields = '__all__'
        read_only_fields = ('id', 'food_name', 'food_category', 'age_month_start', 'age_month_end', 'description', 'recommended', 'preparation_tips', 'created_at', 'updated_at')

class EmailTokenObtainPairSerializer(TokenObtainPairSerializer):
    username_field = 'email'
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Remove the default username field and add email field
        self.fields.pop('username', None)
        self.fields['email'] = serializers.EmailField()

    def validate(self, attrs):
        email = attrs.get("email")
        password = attrs.get("password")

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            raise serializers.ValidationError({"detail": "Invalid email or password"})

        # Verify the password
        if not user.check_password(password):
            raise serializers.ValidationError({"detail": "Invalid email or password"})
        
        if not user.is_active:
            raise serializers.ValidationError({"detail": "User account is disabled"})

        # Generate the tokens manually
        refresh = self.get_token(user)
        
        data = {
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        }

        return data