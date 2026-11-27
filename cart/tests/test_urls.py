from django.test import SimpleTestCase
from django.urls import reverse, resolve

from .helpers import InitUsers
from ..views import CartView, CartItemUpdateDeleteView



class TestUrls(SimpleTestCase):
    
    def test_cart_url(self):
        url = reverse('cart')

        self.assertEqual(resolve(url).func.view_class, CartView)

    def test_cartItems_url(self):
        url = reverse('cartItems')

        self.assertEqual(resolve(url).func.view_class, CartView)

    def test_cartItmes_detail_url(self):
        url = reverse('cartItems_detail', args=[1])
        
        self.assertEqual(resolve(url).func.view_class, CartItemUpdateDeleteView)
    

