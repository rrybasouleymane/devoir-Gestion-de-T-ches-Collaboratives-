from django.urls import path, include

urlpatterns = [
    path('taches/', include('apps.tasks.urls')),
]