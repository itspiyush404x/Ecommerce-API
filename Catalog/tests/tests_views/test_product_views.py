from rest_framework.test import APITestCase
from django.urls import reverse

from Catalog.models import Product, ProductVariant, Attribute, AttributeValue, VariantAttributeValue
from Catalog.tests.helpers import InitProducts, InitUsers




#--------------------------------------------------------------------------
# Testing Product views
#--------------------------------------------------------------------------
class TestProductListCreateViews(APITestCase):

    def setUp(self):
        self.user, self.admin = InitUsers()
        product1, product2 = InitProducts()
        self.url = reverse('products')
        

    def test_product_list_GET(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['count'], 2)
        
        self.assertDictEqual(
            response.data['results'][0],
            {
                'id': 1,
                'name': 'Dell latitude 7390',
                'slug': 'dell-latitude-7390',
                'category': {'id': 1, 'name': 'Electronics', 'slug': 'electronics'},
                'brand': {'id': 1, 'name': 'Dell', 'slug': 'dell', 'logo': '/media/dell.png'},
                'display_image': None,
                'is_active': True
            }
        )

    # test for post request
    def test_admin_can_create_product_POST(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.post(
            self.url,
            data={
                "name":"Dell Mouse",
                "description":"Wireless Mouse",
                "category":1,
                "brand":1,
                "is_active":True,
                "MRP_price":700,
                "selling_price":500,
                "stock_quantity":10
            },
            format='json',
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(Product.objects.count(), 3)

    def test_normal_user_cannot_create_product_POST(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.post(
            self.url,
            data={
                "name":"Dell Mouse",
                "description":"Wireless Mouse",
                "category":1,
                "brand":1,
                "base_price":700,
                "discount_price":500,
                "is_active":True,
            },
            format='json',
        )

        self.assertEqual(response.status_code, 403)
        self.assertEqual(Product.objects.count(), 2)

    def test_unknown_user_cannot_create_product_POST(self):
        response = self.client.post(
            self.url,
            data={
                "name":"Dell Mouse",
                "description":"Wireless Mouse",
                "category":1,
                "brand":1,
                "base_price":700,
                "discount_price":500,
                "is_active":True,
            },
            format='json',
        )

        self.assertIn(response.status_code, [401, 403])
        self.assertEqual(Product.objects.count(), 2)
    
    
    def test_check_variant_created_with_product_POST(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.post(
            self.url,
            data={
                "name":"Dell Mouse",
                "description":"Wireless Mouse",
                "category":1,
                "brand":1,
                "is_active":True,
                "MRP_price":700,
                "selling_price":500,
                "stock_quantity":10
            },
            format='json',
        )

        product = Product.objects.get(name="Dell Mouse")
        self.assertEqual(product.variants.count(), 1)


class TestProductDetailViews(APITestCase):

    def setUp(self):
        self.user, self.admin = InitUsers()
        product1, product2 = InitProducts()
        self.url = reverse('product_detail', args=[product1.slug])


    # test for get request
    def test_product_detail_GET(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertDictEqual(
            response.data,
            {
                "id": 1,
                "name": "Dell latitude 7390",
                "slug": "dell-latitude-7390",
                "category": {
                    "id": 1,
                    "name": "Electronics",
                    "slug": "electronics",
                    "description": "All Electronic from a fan to phone",
                    "parent": None,
                    "is_active": True,
                },
                "brand": {
                    "id": 1,
                    "name": "Dell",
                    "slug": "dell",
                    "logo": "/media/dell.png",
                    "description": "Best Computer and Laptop",
                    "is_active": True,
                },
                "images": [],
                "variants": [],
                "is_active": True,
            }
        )

    
    # test for patch request
    def test_admin_can_update_product_PATCH(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.patch(self.url, data={'description': "Best wireless mouse"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['description'], "Best wireless mouse")

    def test_normal_user_cannot_update_product_PATCH(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.patch(self.url, data={'description': "Best wireless mouse"})

        self.assertEqual(response.status_code, 403)

    def test_unknown_user_cannot_update_product_PATCH(self):
        response = self.client.patch(self.url, data={'description': "Best wireless mouse"})

        self.assertIn(response.status_code, [401, 403])
       

    # test for delete request
    def test_admin_can_delete_product_DELETE(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.delete(self.url)

        self.assertEqual(response.status_code, 204)
        self.assertEqual(Product.objects.count(), 1)
    
    def test_normal_user_cannot_delete_product_DELETE(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.delete(self.url)

        self.assertEqual(response.status_code, 403)
        self.assertEqual(Product.objects.count(), 2)

    def test_unknown_user_cannot_delete_product_DELETE(self):
        response = self.client.delete(self.url)

        self.assertIn(response.status_code, [401, 403])
        self.assertEqual(Product.objects.count(), 2)
        


#--------------------------------------------------------------------------
# Testing Variants views
#--------------------------------------------------------------------------
class TestVariantListCreateViews(APITestCase):

    def setUp(self):
        self.user, self.admin = InitUsers()
        self.Ram = Attribute.objects.create(name="RAM")
        self.Storage = Attribute.objects.create(name="Storage")
        self._16gb = AttributeValue.objects.create(attribute=self.Ram, value='16 GB')
        self._512gb = AttributeValue.objects.create(attribute=self.Storage, value='512 GB')
        self.product1, _ = InitProducts()
        self.variant = ProductVariant.objects.create(product=self.product1, is_active=True, MRP_price=37000, selling_price=25000, stock_quantity=10)
        self.url = reverse('productVariants', args=["dell-latitude-7390"])

    # tests for get request
    def test_product_variant_list_GET(self):
        response = self.client.get(self.url)

        self.assertEqual(response.data, {'count': 1, 'next': None, 'previous': None, 'results': [{'id': 1, 'name': 'Dell latitude 7390', 'MRP_price': '37000.00', 'selling_price': '25000.00', 'stock_quantity': 10, 'is_active': True, 'attributes': [], 'display_image': None}]})
    
    # tests for post request
    def test_admin_can_create_variant_POST(self):
        self.client.force_authenticate(self.admin)

        response = self.client.post(
            self.url,
            {
                "MRP_price":30000,
                "selling_price":27000,
                "stock_quantity":12,
                "is_active":True,
                "attribute_values_ids":[self._16gb.pk, self._512gb.pk],
            }
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(
            response.data,
            {
                "id": 2,
                "name": "Dell latitude 7390 - 16 GB/512 GB",
                "MRP_price": "30000.00",
                "selling_price": "27000.00",
                "stock_quantity": 12,
                "is_active": True,
                "attributes": [
                    {"attribute": "RAM", "value": "16 GB"},
                    {"attribute": "Storage", "value": "512 GB"},
                ],
                "display_image": None,
            }
        )

    def test_normal_user_cannot_create_variant_POST(self):
        self.client.force_authenticate(self.user)

        response = self.client.post(
            self.url,
            {
                "MRP_price":30000,
                "selling_price":27000,
                "stock_quantity":12,
                "is_active":True,
                "attribute_values_ids":[self._16gb.pk, self._512gb.pk],
            }
        )

        self.assertEqual(response.status_code, 403)

    def test_unknown_user_cannot_create_variant_POST(self):
        self.client.force_authenticate(self.user)

        response = self.client.post(
            self.url,
            {
                "MRP_price":30000,
                "selling_price":27000,
                "stock_quantity":12,
                "is_active":True,
                "attribute_values_ids":[self._16gb.pk, self._512gb.pk],
            }
        )

        self.assertIn(response.status_code, [401, 403])

    def test_selling_price_greater_than_MRP_cannnot_be_added_POST(self):
        self.client.force_authenticate(self.admin)

        response = self.client.post(
            self.url,
            {
                "MRP_price":30000,
                "selling_price":47000,
                "stock_quantity":12,
                "is_active":True,
                "attribute_values_ids":[self._16gb.pk, self._512gb.pk],
            }
        )

        self.assertEqual(response.status_code, 400)

    def test_unknown_attribute_value_id_gives_400(self):
        self.client.force_authenticate(self.admin)

        response = self.client.post(
            self.url,
            {
                "MRP_price":30000,
                "selling_price":27000,
                "stock_quantity":12,
                "is_active":True,
                "attribute_values_ids":[5, self._512gb.pk],
            }
        )

        self.assertEqual(response.status_code, 400)

    def test_more_than_1_attribute_values_of_same_attribute_gives_400(self):
        self.client.force_authenticate(self.admin)

        _8gb = AttributeValue.objects.create(attribute=self.Ram, value='8 GB')


        response = self.client.post(
            self.url,
            {
                "MRP_price":30000,
                "selling_price":27000,
                "stock_quantity":12,
                "is_active":True,
                "attribute_values_ids":[self._16gb.pk, _8gb.pk],
            }
        )

        self.assertEqual(response.status_code, 400)

    def test_same_attribute_combination_gives_201_then_400(self):
        self.client.force_authenticate(self.admin)

        _8gb = AttributeValue.objects.create(attribute=self.Ram, value='8 GB')
        _256gb = AttributeValue.objects.create(attribute=self.Storage, value='256 GB')

        response1 = self.client.post(
            self.url,
            {
                "MRP_price":30000,
                "selling_price":27000,
                "stock_quantity":12,
                "is_active":True,
                "attribute_values_ids":[_8gb.pk, _256gb.pk],
            }
        )

        response2 = self.client.post(
            self.url,
            {
                "MRP_price":30000,
                "selling_price":27000,
                "stock_quantity":12,
                "is_active":True,
                "attribute_values_ids":[_8gb.pk, _256gb.pk],
            }
        )
        self.assertEqual(response1.status_code, 201)
        self.assertEqual(response2.status_code, 400)


class TestVariantDetailViews(APITestCase):

    def setUp(self):
        self.user, self.admin = InitUsers()
        self.Ram = Attribute.objects.create(name="RAM")
        self.Storage = Attribute.objects.create(name="Storage")
        self._16gb = AttributeValue.objects.create(attribute=self.Ram, value='16 GB')
        self._512gb = AttributeValue.objects.create(attribute=self.Storage, value='512 GB')
        self.product1, _ = InitProducts()
        self.variant = ProductVariant.objects.create(product=self.product1, is_active=True, MRP_price=37000, selling_price=25000, stock_quantity=10)
        VariantAttributeValue.objects.create(variant=self.variant, attribute=self.Ram, attribute_value=self._16gb)
        VariantAttributeValue.objects.create(variant=self.variant, attribute=self.Storage, attribute_value=self._512gb)
        self.url = reverse('variant_detail', args=[1])
        self.url404 = reverse('variant_detail', args=[5])

    
    # tests for get requests
    def test_variant_detail_GET(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
    
    def test_variant_detail_with_unknown_variant_id_GET(self):
        response = self.client.get(self.url404)

        print(f"\n\n{response.data}\n\n")
        self.assertEqual(response.status_code, 404)
    

    # tests for patch requeats
    def test_patch_for_unknown_variant_id_PATCH(self):
        self.client.force_authenticate(self.admin)

        response = self.client.patch(
            self.url404,
            {
                "stock_quantity":20
            }
        )
        self.assertEqual(response.status_code, 404)

    def test_admin_can_update_variant_PATCH(self):
        self.client.force_authenticate(self.admin)

        response = self.client.patch(
            self.url,
            {
                "stock_quantity":20
            }
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["stock_quantity"], 20)

    def test_normal_user_cannot_update_variant_PATCH(self):
        self.client.force_authenticate(self.user)

        response = self.client.patch(
            self.url,
            {
                "stock_quantity":20
            }
        )
        self.assertEqual(response.status_code, 403)

    def test_unknown_user_cannot_update_variant_PATCH(self):
        response = self.client.patch(
            self.url,
            {
                "stock_quantity":20
            }
        )
        self.assertIn(response.status_code, [401, 403])

    def test_updating_variant_attribute_values_PATCH(self):
        self.client.force_authenticate(self.admin)

        _8gb = AttributeValue.objects.create(attribute=self.Ram, value='8 GB')
        _256gb = AttributeValue.objects.create(attribute=self.Storage, value='256 GB')

        response = self.client.patch(
            self.url,
            {
                "attribute_values_ids":[_8gb.pk, _256gb.pk]
            }
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["attributes"], [{'attribute': 'RAM', 'value': '8 GB'}, {'attribute': 'Storage', 'value': '256 GB'}])


    # tests for delete requests
    def test_delete_for_unknown_variant_id_PATCH(self):
        self.client.force_authenticate(self.admin)

        response = self.client.delete(self.url404)

        self.assertEqual(response.status_code, 404)

    def test_last_variant_of_product_cannot_be_deleted_DELETE(self):
        self.client.force_authenticate(self.admin)

        response = self.client.delete(self.url)

        self.assertEqual(response.status_code, 400)
        self.assertEqual(self.product1.variants.count(), 1)

    def test_admin_can_delete_variant_DELETE(self):
        variant2 = ProductVariant.objects.create(product=self.product1, is_active=True, MRP_price=35000, selling_price=23000, stock_quantity=12)

        self.client.force_authenticate(self.admin)

        response = self.client.delete(reverse('variant_detail', args=[2]))

        self.assertEqual(response.status_code, 204)

    def test_normal_user_cannot_delete_variant_DELETE(self):
        self.client.force_authenticate(self.user)

        response = self.client.delete(self.url)

        self.assertEqual(response.status_code, 403)

    def test_unknown_user_cannot_delete_variant_DELETE(self):
        response = self.client.delete(self.url)

        self.assertIn(response.status_code, [401, 403])

    