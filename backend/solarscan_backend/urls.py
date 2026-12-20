# S1-3: Root URL config - auth routes wired in sprint 1, full api routes in core.urls (sprint 7)
from django.contrib import admin
from django.urls import path

from core import views_auth
from core import views_inspection, views_consent, views_upload
urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/csrf/', views_auth.CSRFTokenView.as_view(), name='csrf'),
    path('api/auth/register/', views_auth.RegisterView.as_view(), name='register'),
    path('api/auth/login/', views_auth.LoginView.as_view(), name='login'),
    path('api/auth/logout/', views_auth.LogoutView.as_view(), name='logout'),
    path('api/auth/me/', views_auth.MeView.as_view(), name='me'),
    path('api/inspections/', views_inspection.InspectionListCreateView.as_view()),
    path('api/inspections/<str:reference>/', views_inspection.InspectionDetailView.as_view()),
    path('api/inspections/<str:reference>/consent/', views_consent.ConsentView.as_view()),
    path('api/inspections/<str:reference>/images/', views_upload.ImageUploadView.as_view()),
    path('api/inspections/<str:reference>/analyze/', views_inspection.InspectionAnalyzePlaceholderView.as_view()),
]
