from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .views import *
urlpatterns = [
    path('token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('tasks/', Tasklist.as_view(), name='task_list'),
    path('tasks/<int:id>/', TaskUpdate.as_view(), name='task_update'),
    path('tasks/<int:id>/report/', TaskReport.as_view(), name='task_report'),
]