from rest_framework import status
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import AllowAny
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from rest_framework.filters import OrderingFilter

from django.shortcuts import get_object_or_404
from django.contrib.auth.models import User

from .pagination import TodoPagination
from .serializers import UserRegistrationSerializer, UserSerializer, TODOSerializer, TODOCreateSerializer, \
    TODOUpdateSerializer
from .models import Todo
from .filterAndSorting import TODOFilter, TODOOrdering


@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    user = get_object_or_404(User, username=request.data['username'])

    if not user.check_password(request.data['password']):
        return Response({'detail': 'Not found'}, status=status.HTTP_404_NOT_FOUND)
    token, created = Token.objects.get_or_create(user=user)
    serializer = UserSerializer(instance=user)
    return Response({'token': token.key, 'user': serializer.data}, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([AllowAny])
def signup(request):
    serializer = UserRegistrationSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        token = Token.objects.create(user=user)
        return Response({'token': token.key, 'user': serializer.data}, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
def logout(request):
    request.user.auth_token.delete()

    return Response({"detail": "Successfully logged out."}, status=status.HTTP_200_OK)


@api_view(['GET'])
def get_users(request):
    user = User.objects.all()

    serializer = UserSerializer(user, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['GET'])
def get_user_info(request):
    serializer = UserSerializer(request.user)
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['GET', 'POST'])
def todos(request):
    if request.method == 'GET':
        queryset = Todo.objects.filter(owner=request.user)

        todo_filter = TODOFilter(request.GET, queryset=queryset)
        queryset = todo_filter.qs

        ordering = OrderingFilter()
        queryset = ordering.filter_queryset(request, queryset, TODOOrdering())

        paginator = TodoPagination()
        result_page = paginator.paginate_queryset(queryset, request)

        serializer = TODOSerializer(result_page, many=True)
        return paginator.get_paginated_response(serializer.data)

    if request.method == 'POST':
        serializer = TODOCreateSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(owner=request.user)
            return Response({'todo': serializer.data}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PUT', 'DELETE'])
def todo_detail(request, pk):
    todo = get_object_or_404(Todo, id=pk, owner=request.user)

    if request.method == 'GET':
        serializer = TODOSerializer(todo)
        return Response(serializer.data, status=status.HTTP_200_OK)

    if request.method == 'PUT':
        if todo.owner != request.user:
            raise PermissionDenied('You do not have permission to modify this task')

        serializer = TODOUpdateSerializer(todo, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    if request.method == 'DELETE':
        todo.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
