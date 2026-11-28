from rest_framework import serializers
from .models import Product, Category, Brand, ProductImage, ProductVariant, VariantAttributeValue, Attribute, AttributeValue
from django.db import transaction

# ---------------------------------------------------------------------
# CATEGORY
# ---------------------------------------------------------------------
class CategoryMiniSerializer(serializers.ModelSerializer):

    class Meta:
        model = Category
        fields = ("id", "name", "slug")

class CategoryDetailSerializer(CategoryMiniSerializer):
    parent = CategoryMiniSerializer(read_only=True)

    class Meta(CategoryMiniSerializer.Meta):
        fields = CategoryMiniSerializer.Meta.fields + ("description", "parent", "is_active")

class CategoryTreeSerializer(CategoryMiniSerializer):
    """Used for /categories/ (menu tree).
 
    In the view, start from top-level categories only:
        Category.objects.filter(parent__isnull=True, is_active=True)
    """
 
    children = serializers.SerializerMethodField()
 
    class Meta(CategoryMiniSerializer.Meta):
        fields = CategoryMiniSerializer.Meta.fields + ("children",)
 
    def get_children(self, obj):
        kids = obj.children.filter(is_active=True)
        return CategoryTreeSerializer(kids, many=True, context=self.context).data

class CategoryWriteSerializer(serializers.ModelSerializer):

    class Meta:
        model = Category
        fields = ("name", "description", "parent", "is_active")


# ---------------------------------------------------------------------
# BRAND
# ---------------------------------------------------------------------
class BrandMiniSerializer(serializers.ModelSerializer):

    class Meta:
        model = Brand
        fields = ("id", "name", "slug", "logo")

class BrandDetailSerializer(BrandMiniSerializer):

    class Meta(BrandMiniSerializer.Meta):
        model = Brand
        fields = BrandMiniSerializer.Meta.fields + ("description", "is_active")

class BrandWriteSerializer(serializers.ModelSerializer):

    class Meta:
        model = Brand
        fields = ("name", "description", "logo", "is_active")





# ---------------------------------------------------------------------
# PRODUCT IMAGE
# ---------------------------------------------------------------------
class ProductImageSerializer(serializers.ModelSerializer):

    class Meta:
        model = ProductImage
        fields = ("id", "url", "display_order")



# ---------------------------------------------------------------------
# VARIANT Attribute
# ---------------------------------------------------------------------
class VariantAttributeSerializer(serializers.ModelSerializer):
    attribute = serializers.CharField(source="attribute.name")
    value = serializers.CharField(source="attribute_value.value")

    class Meta:
        model = VariantAttributeValue
        fields = ('attribute', 'value')


# ---------------------------------------------------------------------
# PRODUCT VARIANT
# ---------------------------------------------------------------------
class ProductVariantSerializer(serializers.ModelSerializer):
    display_image = serializers.SerializerMethodField()
    attributes = VariantAttributeSerializer(many=True, read_only=True)

    class Meta:
        model = ProductVariant
        fields = ("id", "name", "MRP_price", "selling_price", "stock_quantity", "is_active", "attributes", "display_image")

    def get_display_image(self, obj):
        image = obj.images.all().order_by("display_order").first()

        if image:
            return str(image.url)

        return None


class ProductVariantWriteSerializer(serializers.ModelSerializer):
    attribute_values_ids = serializers.ListField(child=serializers.IntegerField(), write_only=True, required=False)

    class Meta:
        model = ProductVariant
        fields = ("MRP_price", "selling_price", "stock_quantity", "is_active", "attribute_values_ids")

    
    def validate_attribute_values_ids(self, ids):
        ids = list(set(ids))
        values = AttributeValue.objects.filter(pk__in=ids)
        if values.count() != len(ids):
            raise serializers.ValidationError("One or More Attribute values does not exits")
        
        attribute_ids = [v.attribute for v in values]
        if len(attribute_ids) != len(set(attribute_ids)):
            raise serializers.ValidationError("A variant can have only one value per attribute.")
        
        return ids

    def validate(self, data):
        MRP_price = data.get("MRP_price", getattr(self.instance, "MRP_price", None))
        selling_price = data.get("selling_price", getattr(self.instance, "selling_price", None))

        if MRP_price is not None and selling_price is not None and MRP_price < selling_price:
            raise serializers.ValidationError("selling price can't be greater than MRP")
        

        # check for existing variants with same combination for attribute values
        if self.instance is None or "attribute_values_ids" in data:
            new_set = set(data.get("attribute_values_ids", []))
            product = self.context["product"]
            other_variants = product.variants.prefetch_related("attributes").all()
            if self.instance is not None:
                other_variants = other_variants.exclude(pk=self.instance.pk)
            for other_variant in other_variants:
                if {a.attribute_value_id for a in other_variant.attributes.all()} == new_set:
                    raise serializers.ValidationError("A variant with these attributes already exists for this product.")
        
        return data

    def _set_attributes(self, variant, ids):
        for a in variant.attributes.all():
            a.delete()

        for value_id in ids:
            VariantAttributeValue.objects.create(variant=variant, attribute_value_id=value_id)

    @transaction.atomic
    def create(self, validated_data):
        ids = validated_data.pop("attribute_values_ids", [])
        variant = ProductVariant.objects.create(product=self.context["product"], **validated_data)
        self._set_attributes(variant, ids)
        return variant


    @transaction.atomic
    def update(self, instance, validated_data):
        ids = validated_data.pop("attribute_values_ids", None)
        instance = super().update(instance, validated_data)
        if ids is not None:
            self._set_attributes(instance, ids)
        return instance

    






# ---------------------------------------------------------------------
# PRODUCT
# ---------------------------------------------------------------------

class ProductListSerializer(serializers.ModelSerializer):
    category = CategoryMiniSerializer(read_only=True)
    brand = BrandMiniSerializer(read_only=True)
    display_image = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "slug",
            "category",
            "brand",
            "display_image",
            "is_active",
  
        ]

    def get_display_image(self, obj):
        image = obj.images.all().order_by("display_order").first()

        if image:
            return str(image.url)

        return None

class ProductDetailSerializer(serializers.ModelSerializer):
    category = CategoryDetailSerializer(read_only=True)
    brand = BrandDetailSerializer(read_only=True)
    images = ProductImageSerializer(read_only=True, many=True)
    variants = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "slug",
            "category",
            "brand",
            "images",
            "variants",
            "is_active",
  
        ]

    def get_variants(self, obj):
        variants = obj.variants.all()
        serializer = ProductVariantSerializer(variants, many=True)
        return serializer.data


class ProductWriteSerializer(serializers.ModelSerializer):

    class Meta:
        model = Product
        fields = [
            "name",
            "description",
            "category",
            "brand",
            "is_active",
            "MRP_price",
            "selling_price",
            "stock_quantity"
        ]

    MRP_price = serializers.DecimalField(max_digits=30, decimal_places=2, write_only=True, required=True, min_value=0)
    selling_price = serializers.DecimalField(max_digits=30, decimal_places=2, write_only=True, required=True, min_value=0)
    stock_quantity = serializers.IntegerField(write_only=True, required=False, min_value=0, default=0)
    
    def create(self, validated_data):
        MRP_price = validated_data.pop('MRP_price')
        selling_price = validated_data.pop('selling_price')
        stock_quantity = validated_data.pop('stock_quantity', 0)

        product = super().create(validated_data)
        ProductVariant.objects.create(
            product=product,
            MRP_price = MRP_price,
            selling_price = selling_price,
            stock_quantity = stock_quantity
        )

        return product

    


        

    


     