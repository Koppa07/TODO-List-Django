from django.urls import path, include

from . import views

user_patterns = [
    path('signup/', views.signup, name='signup'),
    path('login/', views.login, name='login'),
    path('get_users/', views.get_users, name='get_users'),
]

todo_patterns = [
    path('get_todos/', views.get_todos, name='get_todos'),
    path('create_todo/', views.create_todo, name='create_todo'),
    path('get_todo/<int:pk>/', views.get_todo_by_id, name='get_todo_by_id'),
    path('update_todo/<int:pk>/', views.modify_todo, name='update_todo'),
    path('delete_todo/<int:pk>/', views.delete_todo, name='delete_todo')
]

urlpatterns = [
    path('user/', include(user_patterns)),
    path('todo/', include(todo_patterns))
]
