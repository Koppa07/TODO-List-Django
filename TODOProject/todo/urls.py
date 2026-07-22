from django.urls import path, include

from . import views

user_patterns = [
    path('signup/', views.signup, name='signup'),
    path('login/', views.login, name='login'),
    path('get/', views.get_users, name='get_users'),
    path('get_info/', views.get_user_info, name='get_user_info'),
    path('logout/', views.logout, name='logout')
]

urlpatterns = [
    path('user/', include(user_patterns)),
    path('todos/', views.todos, name='todos'),
    path('todos/<int:pk>/', views.todo_detail, name='todo_details')
]
