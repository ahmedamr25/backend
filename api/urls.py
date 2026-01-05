from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    RegisterView, ProfileView, SyncView, BabyViewSet, MeasurementViewSet,
    VaccinationViewSet, AppointmentViewSet, MilestoneViewSet,
    FeedingLogViewSet, NutritionalGuideViewSet
)
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
from .views import EmailTokenObtainPairView


router = DefaultRouter()
router.register(r'babies', BabyViewSet, basename='baby')
router.register(r'measurements', MeasurementViewSet, basename='measurement')
router.register(r'vaccinations', VaccinationViewSet, basename='vaccination')
router.register(r'appointments', AppointmentViewSet, basename='appointment')
router.register(r'milestones', MilestoneViewSet, basename='milestone')
router.register(r'feeding-logs', FeedingLogViewSet, basename='feeding-log')
router.register(r'nutritional-guides', NutritionalGuideViewSet, basename='nutritional-guide')

urlpatterns = [
    path('auth/register/', RegisterView.as_view(), name='auth_register'),
    path('auth/login/', EmailTokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('auth/profile/', ProfileView.as_view(), name='auth_profile'),
    path('sync/', SyncView.as_view(), name='sync'),
    path('', include(router.urls)),
]
