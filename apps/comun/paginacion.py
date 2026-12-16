from rest_framework.pagination import PageNumberPagination


class PaginacionCatalogo(PageNumberPagination):
    page_size = 12


class PaginacionTabla(PageNumberPagination):
    page_size = 20
