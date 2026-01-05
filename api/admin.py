from django.contrib import admin
from .models import Baby, Measurement, Vaccination

# Register your models here.

@admin.register(Baby)
class BabyAdmin(admin.ModelAdmin):
   class BabyAdmin(admin.ModelAdmin):
    list_display = ['name', 'gender', 'birth_date', 'user', 'created_at']
    list_filter = ['gender', 'created_at']
    search_fields = ['name', 'user__username']

@admin.register(Measurement)
class MeasurementAdmin(admin.ModelAdmin):
    list_display = ['baby', 'measurement_date', 'weight', 'height', 'head_circumference']
    list_filter = ['measurement_date']
    search_fields = ['baby__name']

@admin.register(Vaccination)
class VaccinationAdmin(admin.ModelAdmin):
    list_display = ['baby','vaccine_name', 'scheduled_date', 'status','reminder_sent']
    list_filter = ['status', 'scheduled_date']
    search_fields = ['vaccine_name', 'baby__name']

from .models import Appointment, Milestone, FeedingLog, NutritionalGuide

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ['baby', 'appointment_date', 'doctor_name', 'status']

@admin.register(Milestone)
class MilestoneAdmin(admin.ModelAdmin):
    list_display = ['baby', 'milestone_name', 'milestone_type', 'status']

@admin.register(FeedingLog)
class FeedingLogAdmin(admin.ModelAdmin):
    list_display = ['baby', 'log_date', 'food_type', 'food_name']

@admin.register(NutritionalGuide)
class NutritionalGuideAdmin(admin.ModelAdmin):
    list_display = ['food_name', 'age_month_start', 'age_month_end', 'recommended']


