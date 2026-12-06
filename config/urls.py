from django.urls import path
from eda import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("api/health", views.health),
    path("api/datasets", views.datasets),
    path("api/datasets/<int:pk>", views.dataset_detail),
    path("api/datasets/<int:pk>/describe", views.describe_view),
    path("api/datasets/<int:pk>/correlation", views.correlation_view),
    path("api/datasets/<int:pk>/regression", views.regression_view),
    path("api/datasets/<int:pk>/histogram", views.histogram_view),
]
