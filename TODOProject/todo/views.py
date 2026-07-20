from rest_framework import status
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import AllowAny
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.authtoken.models import Token

from django.shortcuts import get_object_or_404
from django.contrib.auth.models import User

from .pagination import TodoPagination
from .serializers import UserRegistrationSerializer, UserSerializer, TODOSerializer, TODOCreateSerializer
from .models import Todo


@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    user = get_object_or_404(User, email=request.data['email'])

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


@api_view(['GET'])
def test_token(request):
    return Response('Passed for {}'.format(request.user.username))


@api_view(['GET'])
def get_users(request):
    user = User.objects.all()

    serializer = UserSerializer(user, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['GET'])
def get_todos(request):
    todos = Todo.objects.filter(owner=request.user)

    paginator = TodoPagination()
    result_page = paginator.paginate_queryset(todos, request)

    serializer = TODOSerializer(result_page, many=True)
    return paginator.get_paginated_response(serializer.data)


@api_view(['POST'])
def create_todo(request):
    serializer = TODOCreateSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save(owner=request.user)
        return Response({'todo': serializer.data}, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
def get_todo_by_id(request, pk):
    todo = get_object_or_404(Todo, id=pk, owner=request.user)

    serializer = TODOSerializer(todo)
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['DELETE'])
def delete_todo(request, pk):
    todo = get_object_or_404(Todo, id=pk, owner=request.user)
    todo.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(['PUT'])
def modify_todo(request, pk):
    todo = get_object_or_404(Todo, id=pk)

    if todo.owner != request.user:
        raise PermissionDenied('You do not have permission to modify this task')

    serializer = TODOCreateSerializer(todo, data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
