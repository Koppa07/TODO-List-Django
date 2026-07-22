from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from .models import Todo
from django.urls import reverse
from rest_framework import status
from rest_framework.authtoken.models import Token


class TodoDetailsTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='user', email='useremail@mail.ru', password='userpass')
        self.client.force_authenticate(user=self.user)
        self.todo = Todo.objects.create(title='Test todo', description='Test description', owner=self.user)
        self.url = reverse('todo_details', kwargs={'pk': self.todo.pk})

    def test_get_todo(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["title"], "Test todo")

    def test_partial_modifying_todo(self):
        data = {"title": "Test modify todo"}
        response = self.client.put(self.url, data)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["title"], "Test modify todo")

    def test_modify_todo(self):
        data = {"title": "Test full modify todo", "description": "Test modify description", "completed": True}
        response = self.client.put(self.url, data)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["title"], "Test full modify todo")
        self.assertEqual(response.data["description"], "Test modify description")
        self.assertEqual(response.data["completed"], True)

    def test_delete_todo(self):
        response = self.client.delete(self.url)

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Todo.objects.count(), 0)

    def test_unauthorized_user(self):
        self.client.force_authenticate(user=None)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_user_cannot_update_foreign_todo(self):
        other_user = User.objects.create_user(username='otheruser', email='otheruser@mail.ru', password='otheruserpass')
        other_todo = Todo.objects.create(title='Other todo', description='Other description', owner=other_user)
        response = self.client.get(f'api/todo/{other_todo.id}/')

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)


class TodosTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='user', email='useremail@mail.ru', password='userpass')
        self.client.force_authenticate(user=self.user)
        self.todo = Todo.objects.create(title='Test todo', description='Test description', owner=self.user)
        self.todo = Todo.objects.create(title='Test todo 1', description='Test description', owner=self.user)
        self.url = reverse('todos')

    def test_create_todo(self):
        data = {"title": "New test todo", "description": "New test description"}
        response = self.client.post(self.url, data)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Todo.objects.count(), 3)

    def test_get_todos(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["data"]), 2)

    def test_paginate_todos(self):
        for i in range(15):
            Todo.objects.create(title=f'Todo {i}', owner=self.user)
        response = self.client.get('/api/todos/?page=2&limit=5')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["page"], 2)
        self.assertEqual(response.data["limit"], 5)
        self.assertEqual(len(response.data["data"]), 5)

    def test_filter_todos(self):
        Todo.objects.create(title='Todo', owner=self.user, completed=True)
        response = self.client.get('/api/todos/?completed=true')

        self.assertEqual(len(response.data["data"]), 1)

    def test_sorting_todos(self):
        Todo.objects.create(title=f'A', owner=self.user)
        Todo.objects.create(title=f'B', owner=self.user)
        Todo.objects.create(title=f'C', owner=self.user)
        response = self.client.get('/api/todos/?ordering=title')

        titles = [todo["title"] for todo in response.data["data"]]
        self.assertEqual(titles, ["A", "B", "C", 'Test todo', 'Test todo 1'])

    def test_unauthorized_user(self):
        self.client.force_authenticate(user=None)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class SignupTests(APITestCase):
    def test_success(self):
        data = {"username": "User", "email": "user@mail.ru", "password": "pass123", "password2": "pass123"}
        response = self.client.post('/api/user/signup/', data)
        user = User.objects.get(email="user@mail.ru")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(User.objects.count(), 1)
        self.assertTrue(User.objects.filter(email="user@mail.ru").exists())
        self.assertTrue(Token.objects.filter(user=user).exists())

    def test_passwords_do_not_match(self):
        data = {"username": "User", "email": "user@mail.ru", "password": "pass123", "password2": "pass12"}
        response = self.client.post('/api/user/signup/', data)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_user_exists(self):
        User.objects.create_user(username="User", email="user@mail.ru", password="pass123")
        data = {"username": "User", "email": "user@mail.ru", "password": "pass123", "password2": "pass123"}
        response = self.client.post('/api/user/signup/', data)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class LoginTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="User", email="user@mail.ru", password="pass123")
        self.url = reverse('login')

    def test_success(self):
        data = {"username": "User", "password": "pass123"}
        response = self.client.post(self.url, data)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("token", response.data)
        self.assertEqual(response.data["user"]["email"], "user@mail.ru")

    def test_wrong_pass(self):
        data = {"username": "User", "password": "pass1234"}
        response = self.client.post(self.url, data)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_wrong_username(self):
        data = {"username": "User1", "password": "pass123"}
        response = self.client.post(self.url, data)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)


class UserInfoTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="User", email="user@mail.ru", password="pass123")
        self.client.force_authenticate(self.user)
        self.url = reverse('get_user_info')

    def test_get_info(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['username'], 'User')

    def test_unauthorized(self):
        self.client.force_authenticate(user=None)
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class UsersTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="User", email="user@mail.ru", password="pass123")
        self.client.force_authenticate(self.user)
        User.objects.create_user(username="User1", password="12345678")
        self.url = reverse('get_users')

    def test_get_info(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_unauthorized(self):
        self.client.force_authenticate(user=None)
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class LogoutTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="User", email="user@mail.ru", password="pass123")
        self.token = Token.objects.create(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {self.token.key}')
        self.url = reverse('logout')

    def test_success(self):
        response = self.client.post(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(Token.objects.filter(user=self.user).exists())

    def test_unauthorized(self):
        self.client.force_authenticate(user=None)
        response = self.client.post(self.url)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_token_invalid_after_logout(self):
        self.client.post(self.url)
        response = self.client.get("/api/todos/")

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
