# Standard Library Imports
import json
import os

# Third-Party Library Imports (Django)
from django.views.decorators.csrf import csrf_exempt

# Third-Party Library Imports (Django REST Framework)
from rest_framework import status
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated, AllowAny, IsAdminUser, IsAuthenticatedOrReadOnly
from rest_framework.decorators import permission_classes

# # Local Application / Custom Imports
    # from decorators import rate_limit_fixed_window, rate_limit_sliding_window
from Catalog.models import Product, Category, Brand, ProductVariant
from Catalog.Utils.validation import valid_cart, valid_product
from .serializers import (
    ProductListSerializer,
    ProductDetailSerializer,
    ProductWriteSerializer,
    CategoryTreeSerializer,
    CategoryWriteSerializer,
    CategoryDetailSerializer,
    BrandMiniSerializer,
    BrandWriteSerializer,
    BrandDetailSerializer,
    ProductVariantSerializer,
    ProductVariantWriteSerializer
)


# Create your views here.

# ---------------------------------------------------------------------
# PRODUCT
# ---------------------------------------------------------------------

class ProductListCreate(APIView):

    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]
        elif self.request.method == "POST":
            return [IsAdminUser()]

        return [IsAdminUser()]

    def get(self, request):

        products = Product.objects.prefetch_related("images").all()

        paginator = PageNumberPagination()

        paginator.page_size = 10

        page = paginator.paginate_queryset(products, request)

        serializer = ProductListSerializer(page, many=True)

        return paginator.get_paginated_response(serializer.data)

    def post(self, request):

        serializer = ProductWriteSerializer(data=request.data)

        if serializer.is_valid():

            serializer.save()

            return Response(
                serializer.data,
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

class ProductDetail(APIView):

    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]
        elif self.request.method == "POST":
            return [IsAdminUser()]

        return [IsAdminUser()]

    def get_objects(self, request, slug):
        try:
            return Product.objects.prefetch_related("images", "category", "brand", "variants").get(slug=slug)
        except Product.DoesNotExist:
            return None

    def get(self, request, slug):
        product = self.get_objects(request, slug)

        if product is None:
            return Response(
                {"error": "Product not found"},
                status=status.HTTP_404_NOT_FOUND
            )
        serializer = ProductDetailSerializer(product)

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )

    def patch(self, request, slug):
        product = self.get_objects(request, slug)

        
        if product is None:
            return Response(
                {"error": "Product not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = ProductWriteSerializer(
            product,
            data=request.data,
            partial=True
        )

        if serializer.is_valid():
            serializer.save()
            return Response(
                serializer.data,
                status=status.HTTP_200_OK
            )
        
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )
        

    
    def delete(self, request, slug):

        product = self.get_objects(request=request, slug=slug)

        if product is None:
            return Response(
                {"error": "Product not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        product.delete()

        return Response(
            status=status.HTTP_204_NO_CONTENT
        )


# ---------------------------------------------------------------------
# VARIANT
# ---------------------------------------------------------------------
class VariantListCreate(APIView):

    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]
        elif self.request.method == "POST":
            return [IsAdminUser()]

        return [IsAdminUser()]

    def get_product(self, slug):
        try:
            return Product.objects.prefetch_related('variants', 'variants__attributes__attribute', 'variants__attributes__attribute_value').get(slug=slug)
        except Product.DoesNotExist:
            return None

    def get(self, request, slug):
        product = self.get_product(slug=slug)
        if product is None:
            return Response(
                {"error": "Product not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        variants = product.variants.all()

        paginator = PageNumberPagination()

        paginator.page_size = 10

        page = paginator.paginate_queryset(variants, request)

        serializer = ProductVariantSerializer(page, many=True)

        return paginator.get_paginated_response(serializer.data)

    
    def post(self, request, slug):
        product = self.get_product(slug)
        if product is None:
            return Response({"error": "Product not found"}, status=status.HTTP_404_NOT_FOUND)

        serializer = ProductVariantWriteSerializer(data=request.data, context={"product": product})
        if serializer.is_valid():
            variant = serializer.save()
            variant.refresh_from_db()          # name was updated in the database
            return Response(ProductVariantSerializer(variant).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class VariantDetail(APIView):

    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]
        elif self.request.method == "POST":
            return [IsAdminUser()]

        return [IsAdminUser()]

    def get_variant(self, pk):
        try:
            return ProductVariant.objects.prefetch_related('attributes__attribute', 'attributes__attribute_value').get(pk=pk)
        except ProductVariant.DoesNotExist:
            return None


    def get(self, request, pk):
        variant = self.get_variant(pk=pk)
        if variant is None:
            return Response({"error":"Variant does not exist!"}, status=status.HTTP_404_NOT_FOUND)

        serializer = ProductVariantSerializer(variant)

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )

    def patch(self, request, pk):
        variant = self.get_variant(pk=pk)
        if variant is None:
            return Response({"error":"Variant does not exist!"}, status=status.HTTP_404_NOT_FOUND)

        serializer = ProductVariantWriteSerializer(
            variant,
            data=request.data,
            partial=True,
            context={"product":variant.product}
        )

        if serializer.is_valid():
            variant = serializer.save()
            variant.refresh_from_db()
        
            return Response(
                ProductVariantSerializer(variant).data,
                status=status.HTTP_200_OK
            )
        
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


    def delete(self, request, pk):
        variant = self.get_variant(pk=pk)
        if variant is None:
            return Response({"error":"Variant does not exist!"}, status=status.HTTP_404_NOT_FOUND)

        if variant.product.variants.count() < 2:
            return Response({"error":"Last Variant of a Product cannot be deleted!"}, status=status.HTTP_400_BAD_REQUEST)
 
        variant.delete()

        return Response(
            status=status.HTTP_204_NO_CONTENT
        )


    


        



        
        





# ---------------------------------------------------------------------
# CATEGORY
# ---------------------------------------------------------------------

class CategoryListCreate(APIView):

    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]
        elif self.request.method == "POST":
            return [IsAdminUser()]

        return [IsAdminUser()]


    def get(self, request):

        category = Category.objects.prefetch_related("children").all()

        paginator = PageNumberPagination()

        paginator.page_size = 10

        page = paginator.paginate_queryset(category, request)

        serializer = CategoryTreeSerializer(page, many=True)

        return paginator.get_paginated_response(serializer.data)


    def post(self, request):

        serializer = CategoryWriteSerializer(data=request.data)

        if serializer.is_valid():

            serializer.save()

            return Response(
                serializer.data,
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

class CategoryDetail(APIView):
    def get_objects(self, request, slug):
        try:
            return Category.objects.prefetch_related("parent").get(slug=slug)
        except Category.DoesNotExist:
            return None

    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]
        elif self.request.method == "POST":
            return [IsAdminUser()]

        return [IsAdminUser()]
    
    
    def get(self, request, slug):
        category = self.get_objects(request, slug)

        if category is None:
            return Response(
                {"error": "Category not found"},
                status=status.HTTP_404_NOT_FOUND
            )
        serializer = CategoryDetailSerializer(category)

        return Response(
            serializer.data,
        )

    def patch(self, request, slug):
        category = self.get_objects(request, slug)

        
        if category is None:
            return Response(
                {"error": "Category not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = CategoryWriteSerializer(
            category,
            data=request.data,
            partial=True
            
        )

        if serializer.is_valid():
            serializer.save()
            return Response(
                serializer.data
            )
        
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )
        

    def delete(self, request, slug):

        category = self.get_objects(request, slug)

        if category is None:
            return Response(
                {"error": "Category not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        category.delete()

        return Response(
            status=status.HTTP_204_NO_CONTENT
        )



# ---------------------------------------------------------------------
# BRAND
# ---------------------------------------------------------------------

class BrandListCreate(APIView):

    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]
        elif self.request.method == "POST":
            return [IsAdminUser()]

        return [IsAdminUser()]

    def get(self, request):

        brand = Brand.objects.all()

        paginator = PageNumberPagination()

        paginator.page_size = 10

        page = paginator.paginate_queryset(brand, request)

        serializer = BrandMiniSerializer(page, many=True)

        return paginator.get_paginated_response(serializer.data)

    
    def post(self, request):

        serializer = BrandWriteSerializer(data=request.data)

        if serializer.is_valid():

            serializer.save()

            return Response(
                serializer.data,
                status=status.HTTP_201_CREATED
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

class BrandDetail(APIView):

    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]
        elif self.request.method == "POST":
            return [IsAdminUser()]

        return [IsAdminUser()]

    def get_objects(self, request, slug):
        try:
            return Brand.objects.get(slug=slug)
        except Brand.DoesNotExist:
            return None
    
    def get(self, request, slug):
        brand = self.get_objects(request, slug)

        if brand is None:
            return Response(
                {"error": "Brand not found"},
                status=status.HTTP_404_NOT_FOUND
            )
        serializer = BrandDetailSerializer(brand)

        return Response(
            serializer.data,
        )

    def patch(self, request, slug):
        brand = self.get_objects(request, slug)

        
        if brand is None:
            return Response(
                {"error": "Brand not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = BrandWriteSerializer(
            brand,
            data=request.data,
            partial=True
        )

        if serializer.is_valid():
            serializer.save()
            return Response(
                serializer.data
            )
        
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )
        

    def delete(self, request, slug):

        brand = self.get_objects(request, slug)

        if brand is None:
            return Response(
                {"error": "Brand not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        brand.delete()

        return Response(
            status=status.HTTP_204_NO_CONTENT
        )


