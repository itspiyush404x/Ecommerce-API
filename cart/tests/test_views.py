from rest_framework.test import APITestCase
from django.urls import reverse

from decimal import Decimal

from .helpers import InitUsers, InitProducts, InitProductVarients, InitCartItems, Cart



class TestCartView(APITestCase):

    def setUp(self):
        self.user1, self.user2 = InitUsers()
        product1, product2 = InitProducts()
        varient1, varient2 = InitProductVarients(product1, product2)
        self.url = reverse("cart")


    # test for get cart
    def test_owner_can_get_cart_GET(self):
        self.client.force_authenticate(self.user1)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)

    def test_unauthenticated_user_cannot_get_cart_GET(self):
        response = self.client.get(self.url)

        self.assertIn(response.status_code, [401, 403])

    # test for post cart item to cart
    def test_owner_can_add_items_to_its_cart_POST(self):
        self.client.force_authenticate(self.user1)

        response = self.client.post(
            self.url,
            data={
                'product_variant':1,
                'quantity':2
            }
        )

        get_response = self.client.get(self.url)


        self.assertEqual(response.status_code, 201)
        self.assertEqual(
            get_response.data,
            {
                "id": 1,
                "items": [
                    {
                        "id": 1,
                        "product_variant": {
                            "id": 1,
                            "name": "Dell latitude 7390",
                            "MRP_price": "100.00",
                            "selling_price": "90.00",
                            "stock_quantity": 10,
                            "is_active": True,
                            "attributes": [],
                            "display_image": None,
                        },
                        "price": "90.00",
                        "quantity": 2,
                        "line_total": Decimal("180.00"),
                    }
                ],
                "item_count": 2,
                "subtotal": Decimal("180.00"),
            }
        )

    def test_unauthenticated_user_cannot_add_items_to_cart_POST(self):
        response = self.client.post(
            self.url,
            data={
                'product_variant':1,
                'quantity':2
            }
        )

        
        self.assertIn(response.status_code, [401, 403])



class TestCartItemUpdateDeleteView(APITestCase):

    def setUp(self):
        self.user1, self.user2 = InitUsers()
        product1, product2 = InitProducts()
        varient1, varient2 = InitProductVarients(product1, product2)
        cart = Cart.objects.create(user=self.user1)
        cartItem1, cartItem2 = InitCartItems(cart, varient1, varient2)
        self.url = reverse("cartItems_detail", args=[1])
    

    def test_owner_can_update_cart_item_PATCH(self):
        self.client.force_authenticate(self.user1)

        response = self.client.patch(
            self.url,
            data={
                "quantity":5
            }
        )

        print(f"\n\n{response.data}\n\n")
        self.assertEqual(response.status_code, 200)

    def test_non_owner_cannot_update_cart_item_PATCH(self):
        self.client.force_authenticate(self.user2)

        response = self.client.patch(
            self.url,
            data={
                "quantity":5
            }
        )
        self.assertEqual(response.status_code, 404)

    def test_owner_can_delete_cart_item_DELETE(self):
        self.client.force_authenticate(self.user1)

        response = self.client.delete(self.url)

        self.assertEqual(response.status_code, 204)

    def test_non_owner_cannot_delete_cart_item_DELETE(self):
        self.client.force_authenticate(self.user2)

        response = self.client.delete(self.url)

        self.assertEqual(response.status_code, 404)

