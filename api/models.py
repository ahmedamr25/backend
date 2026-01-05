from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MaxValueValidator, MinValueValidator
from django.utils import timezone

# Create your models here.
class Baby(models.Model):
    GENDER_CHOICES = [
        ('male', 'Garçon'),
        ('female', 'Fille'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='babies')
    name = models.CharField(max_length=100)
    birth_date = models.DateField()
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    birth_weight = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    birth_height = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    birth_head_circumference = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    blood_type = models.CharField(max_length=10, blank=True)
    photo = models.ImageField(upload_to='babies/%Y/%m/', null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'Babies'
        indexes = [
            models.Index(fields=['user']),
        ]
    
    def __str__(self):
        return f"{self.name} ({self.get_gender_display()})"

class Measurement(models.Model):
    baby = models.ForeignKey(Baby, on_delete=models.CASCADE, related_name='measurements')
    measurement_date = models.DateField()
    weight = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    height = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    head_circumference = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    measured_by = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-measurement_date']
        indexes = [
            models.Index(fields=['baby', 'measurement_date']),
        ]
    
    def __str__(self):
        return f"{self.baby.name} - {self.measurement_date}"

class Vaccination(models.Model):
    STATUS_CHOICES = [
        ('scheduled', 'Prévu'),
        ('completed', 'Fait'),
        ('missed', 'Manqué'),
        ('cancelled', 'Annulé'),
    ]
    
    baby = models.ForeignKey(Baby, on_delete=models.CASCADE, related_name='vaccinations')
    vaccine_name = models.CharField(max_length=100)
    vaccine_type = models.CharField(max_length=50, blank=True)
    scheduled_date = models.DateField()
    administered_date = models.DateField(null=True, blank=True)
    administered_by = models.CharField(max_length=100, blank=True)
    location = models.CharField(max_length=100, blank=True)
    batch_number = models.CharField(max_length=50, blank=True)
    notes = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='scheduled')
    reminder_sent = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['scheduled_date']
        indexes = [
            models.Index(fields=['baby', 'scheduled_date']),
        ]
    
    def __str__(self):
        return f"{self.vaccine_name} - {self.baby.name}"

class Appointment(models.Model):
    STATUS_CHOICES = [
        ('scheduled', 'Prévu'),
        ('completed', 'Terminé'),
        ('cancelled', 'Annulé'),
    ]
    baby = models.ForeignKey(Baby, on_delete=models.CASCADE, related_name='appointments')
    appointment_date = models.DateTimeField()
    doctor_name = models.CharField(max_length=100,blank=True)
    speciality = models.CharField(max_length=100,blank=True)
    reason = models.TextField()
    location = models.CharField(max_length=200,blank=True)
    notes = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='scheduled')
    reminder_sent = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-appointment_date']
        indexes = [
            models.Index(fields=['baby', 'appointment_date']),
        ]

    def __str__(self):
        return f"Rendez-vous pour {self.baby.name} avec {self.doctor_name} le {self.appointment_date}"

class Milestone(models.Model):
    TYPE_CHOICES = [
        ('motor', 'Moteur'),
        ('cognitive', 'Cognitif'),
        ('social', 'Social'),
        ('language', 'Langage'),
    ]

    STATUS_CHOICES = [
        ('pending', 'En attente'),
        ('achieved', 'Atteint'),
        ('delayed', 'Retardé'),
    ]
    baby = models.ForeignKey(Baby, on_delete=models.CASCADE, related_name='milestones')
    milestone_type = models.CharField(max_length=50, choices=TYPE_CHOICES)# e.g., Motor, Social, Language
    milestone_name=models.CharField(max_length=100)
    description = models.TextField()
    expected_age_months=models.IntegerField(null=True,blank=True)
    achieved_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    notes = models.TextField(blank=True)
    photo = models.ImageField(upload_to='milestones/%Y/%m/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-achieved_date']
        indexes = [
            models.Index(fields=['baby']),
        ]

    def __str__(self):
        return f"{self.baby.name} - {self.milestone_name}"

class FeedingLog(models.Model):
    FOOD_TYPE_CHOICES = [
        ('breast_milk', 'Lait maternel'),
        ('formula', 'Lait artificiel'),
        ('solid', 'Solide'),
        ('mixed', 'Mixte'),
    ]

    REACTION_CHOICES = [
        ('good', 'Bonne'),
        ('neutral', 'Neutre'),
        ('allergic', 'Allergique'),
        ('refused', 'Refusé'),
    ]

    baby = models.ForeignKey(Baby, on_delete=models.CASCADE, related_name='feeding_logs')
    log_date = models.DateField()
    age_months = models.IntegerField()
    food_type = models.CharField(max_length=20, choices=FOOD_TYPE_CHOICES)
    food_name = models.CharField(max_length=100, blank=True)
    quantity = models.CharField(max_length=50, blank=True)
    time = models.TimeField(null=True, blank=True)
    reaction = models.CharField(max_length=20, choices=REACTION_CHOICES, null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-log_date']

    def __str__(self):
        return f"{self.baby.name} - {self.food_name} - {self.log_date}"

class NutritionalGuide(models.Model):
    age_month_start = models.IntegerField()
    age_month_end = models.IntegerField()
    food_category = models.CharField(max_length=50)
    food_name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    recommended = models.BooleanField(default=True)
    preparation_tips = models.TextField(blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(default=timezone.now)

    def save(self, *args, **kwargs):
        if not self.updated_at:
            self.updated_at = timezone.now()
        super().save(*args, **kwargs)

    class Meta:
        ordering = ['age_month_start','food_name']

    def __str__(self):
        return f"{self.food_name} ({self.age_month_start}-{self.age_month_end} months)"


#STANDARD MILESTONES AND VACCINES
class VaccineSchedule(models.Model):
    vaccine_name = models.CharField(max_length=100)
    recommended_age_months = models.IntegerField()
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(default=timezone.now)

    def save(self, *args, **kwargs):
        if not self.updated_at:
            self.updated_at = timezone.now()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.vaccine_name} ({self.recommended_age_months} months)"

class StandardMilestone(models.Model):
    CATEGORY_CHOICES = [
        ('motor', 'Moteur'),
        ('cognitive', 'Cognitif'),
        ('social', 'Social'),
        ('language', 'Langage'),
    ]
    milestone_name = models.CharField(max_length=100)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    expected_age_months = models.IntegerField()
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(default=timezone.now)

    def save(self, *args, **kwargs):
        if not self.updated_at:
            self.updated_at = timezone.now()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.milestone_name} - {self.expected_age_months} months"