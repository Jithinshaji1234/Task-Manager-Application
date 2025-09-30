from django.urls import path
from . import views

app_name = "tasks_web"

urlpatterns = [
    path("login/", views.admin_login_view, name="admin_login"),
    path("logout/", views.admin_logout_view, name="admin_logout"),
    path("super/dashboard/", views.superadmin_dashboard, name="superadmin_dashboard"),
    path("dashboard/", views.admin_dashboard, name="admin_dashboard"),
    path("users/", views.users_list, name="users_list"),
    path("users/create/", views.user_create, name="user_create"),
    path("users/<int:pk>/update/", views.user_update, name="user_update"),
    path("users/<int:pk>/delete/", views.user_delete, name="user_delete"),
    path("tasks/", views.tasks_list, name="tasks_list"),
    path("tasks/create/", views.task_create, name="task_create"),
    path("tasks/<int:pk>/update/", views.task_update, name="task_update"),
    path("tasks/<int:pk>/delete/", views.task_delete, name="task_delete"),
    path("tasks/<int:pk>/", views.task_detail, name="task_detail"),
]