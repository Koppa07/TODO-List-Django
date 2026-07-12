from tkinter.constants import CASCADE

from django.db import models


class User(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    password = models.CharField()


class Todo(models.Model):
    title = models.CharField(max_length=100)
    description = models.CharField(null=True)

    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='todos_list')

    def __str__(self):
        return f'{self.id} - {self.title}'
