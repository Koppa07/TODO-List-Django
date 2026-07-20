from django.db import models
from django.contrib.auth.models import User


class Todo(models.Model):
     title = models.CharField(max_length=100)
     description = models.CharField(null=True)
     completed = models.BooleanField(default=False)

     owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='todos_list')

     def __str__(self):
         return f'{self.id} - {self.title}'
