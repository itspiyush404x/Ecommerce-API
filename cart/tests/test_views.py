from rest_framework.test import APITestCase
from django.urls import reverse

from .helpers import InitUsers


class TestCartView(APITestCase):

    def setUp(self):
        self.user1, self.user2 = InitUsers()
        self.url = reverse("cart")


    def test_owner_can_get_cart(self):
        self.client.force_authenticate(self.user1)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        print(f"\n\n{response.data}\n\n")