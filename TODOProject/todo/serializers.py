from rest_framework import serializers

from django.contrib.auth.models import User

from . import models


class UserSerializer(serializers.ModelSerializer):
    todos_count = serializers.SerializerMethodField()

    class Meta(object):
        model = User
        fields = ['id', 'username', 'email', 'todos_count']

    def get_todos_count(self, obj):
        return obj.todos_list.count()


class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(style={'input_type': 'password'})
    password2 = serializers.CharField(style={'input_type': 'password'}, write_only=True)

    class Meta(object):
        model = User
        fields = ['username', 'email', 'password', 'password2']
        extra_kwargs = {'password': {'write_only': True}}

    def validate(self, attrs):
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({"password": "Password fields didn't match."})
        return attrs

    def create(self, validated_data):
        return User.objects.create_user(username=validated_data['username'],
                                        email=validated_data['email'],
                                        password=validated_data['password'])


class TODOSerializer(serializers.ModelSerializer):
    class Meta(object):
        model = models.Todo
        fields = ['id', 'title', 'description', 'completed']


class TODOCreateSerializer(serializers.ModelSerializer):
    class Meta(object):
        model = models.Todo
        fields = ['title', 'description']


class TODOUpdateSerializer(serializers.ModelSerializer):
    class Meta(object):
        model = models.Todo
        fields = ['title', 'description', 'completed']
