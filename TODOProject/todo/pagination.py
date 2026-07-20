from rest_framework.pagination import PageNumberPagination

class TodoPagination(PageNumberPagination):
    page = 10
    page_size_query_param = 'limit'
    max_page_size = 100