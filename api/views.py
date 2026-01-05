from rest_framework import generics, permissions, viewsets
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.views import APIView
from django.contrib.auth.models import User
from .models import Baby, Measurement, Vaccination, Appointment, Milestone, FeedingLog, NutritionalGuide
from .serializers import (
    UserSerializer, BabySerializer, MeasurementSerializer, 
    VaccinationSerializer, AppointmentSerializer, MilestoneSerializer,
    FeedingLogSerializer, NutritionalGuideSerializer
)
from .permissions import IsOwner
from datetime import date
from rest_framework_simplejwt.views import TokenObtainPairView
from .serializers import EmailTokenObtainPairSerializer

class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.AllowAny]

class ProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user

class SyncView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        since = request.query_params.get('since')
        user = request.user
        
        if not since:
            return Response({'error': 'since parameter is required (ISO 8601 format)'}, status=400)
        
        try:
            # Simple check if valid datetime, though Django filter handles strings too usually
            # But let's rely on Django's filtering with the string
            pass 
        except ValueError:
             return Response({'error': 'Invalid date format'}, status=400)

        data = {}
        
        # Babies
        babies = Baby.objects.filter(user=user, updated_at__gt=since)
        data['babies'] = BabySerializer(babies, many=True).data
        
        # We need IDs of user's babies for related lookups
        baby_ids = Baby.objects.filter(user=user).values_list('id', flat=True)

        # Measurements
        measurements = Measurement.objects.filter(baby_id__in=baby_ids, updated_at__gt=since)
        data['measurements'] = MeasurementSerializer(measurements, many=True).data

        # Vaccinations
        vaccinations = Vaccination.objects.filter(baby_id__in=baby_ids, updated_at__gt=since)
        data['vaccinations'] = VaccinationSerializer(vaccinations, many=True).data

        # Appointments
        appointments = Appointment.objects.filter(baby_id__in=baby_ids, updated_at__gt=since)
        data['appointments'] = AppointmentSerializer(appointments, many=True).data

        # Milestones
        milestones = Milestone.objects.filter(baby_id__in=baby_ids, updated_at__gt=since)
        data['milestones'] = MilestoneSerializer(milestones, many=True).data

        # FeedingLogs
        feeding_logs = FeedingLog.objects.filter(baby_id__in=baby_ids, updated_at__gt=since)
        data['feeding_logs'] = FeedingLogSerializer(feeding_logs, many=True).data

        return Response(data)

class BabyViewSet(viewsets.ModelViewSet):
    serializer_class = BabySerializer
    permission_classes = [permissions.IsAuthenticated, IsOwner]
    
    def get_queryset(self):
        return Baby.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=True, methods=['get'])
    def summary(self, request, pk=None):
        baby = self.get_object()
        recent_measurements = baby.measurements.order_by('-measurement_date')[:1]
        upcoming_vaccinations = baby.vaccinations.filter(status='scheduled', scheduled_date__gte=date.today()).order_by('scheduled_date')[:3]
        
        data = {
            'latest_weight': recent_measurements[0].weight if recent_measurements else None,
            'latest_height': recent_measurements[0].height if recent_measurements else None,
            'upcoming_vaccinations_count': upcoming_vaccinations.count()
        }
        return Response(data)

    @action(detail=True, methods=['get'])
    def measurements(self, request, pk=None):
        baby = self.get_object()
        measurements = baby.measurements.all()
        serializer = MeasurementSerializer(measurements, many=True)
        return Response(serializer.data)

class MeasurementViewSet(viewsets.ModelViewSet):
    serializer_class = MeasurementSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwner]
    
    def get_queryset(self):
        return Measurement.objects.filter(baby__user=self.request.user)
    
    @action(detail=False, methods=['get'])
    def chart(self, request):
        baby_id = request.query_params.get('baby_id')
        if not baby_id:
            return Response({'error': 'baby_id is required'}, status=400)
        
        measurements = self.get_queryset().filter(baby_id=baby_id).order_by('measurement_date')
        data = {
            'dates': [m.measurement_date.isoformat() for m in measurements],
            'weights': [m.weight for m in measurements],
            'heights': [m.height for m in measurements]
        }
        return Response(data)

class VaccinationViewSet(viewsets.ModelViewSet):
    serializer_class = VaccinationSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwner]
    
    def get_queryset(self):
        return Vaccination.objects.filter(baby__user=self.request.user)
    
    @action(detail=False, methods=['get'])
    def upcoming(self, request):
        vaccinations = self.get_queryset().filter(status='scheduled', scheduled_date__gte=date.today()).order_by('scheduled_date')
        serializer = self.get_serializer(vaccinations, many=True)
        return Response(serializer.data)

class AppointmentViewSet(viewsets.ModelViewSet):
    serializer_class = AppointmentSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwner]
    
    def get_queryset(self):
        return Appointment.objects.filter(baby__user=self.request.user)

    @action(detail=False, methods=['get'])
    def upcoming(self, request):
        appointments = self.get_queryset().filter(appointment_date__gte=date.today()).order_by('appointment_date')
        serializer = self.get_serializer(appointments, many=True)
        return Response(serializer.data)

class MilestoneViewSet(viewsets.ModelViewSet):
    serializer_class = MilestoneSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwner]
    
    def get_queryset(self):
        return Milestone.objects.filter(baby__user=self.request.user)

    @action(detail=False, methods=['get'])
    def pending(self, request):
        # Pending means status is 'pending' OR (if status field didn't exist) achieved_date is None
        # Using status field as per model inspection
        milestones = self.get_queryset().filter(status='pending')
        serializer = self.get_serializer(milestones, many=True)
        return Response(serializer.data)

class FeedingLogViewSet(viewsets.ModelViewSet):
    serializer_class = FeedingLogSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwner]
    
    def get_queryset(self):
        return FeedingLog.objects.filter(baby__user=self.request.user)

class NutritionalGuideViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = NutritionalGuide.objects.all()
    serializer_class = NutritionalGuideSerializer
    permission_classes = [permissions.IsAuthenticated]

class EmailTokenObtainPairView(TokenObtainPairView):
    serializer_class = EmailTokenObtainPairSerializer