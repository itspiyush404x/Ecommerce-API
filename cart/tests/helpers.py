from user.models import User
from cart.models import CartItem

from Catalog.tests.helpers import InitProducts
from Catalog.models import ProductVariant
from cart.models import Cart, CartItem


def InitUsers():
    user1 = User.objects.create_user(
        username="user1", email="user1@gmail.com", password="pass12345", phone=1234567890
    )
    user2 = User.objects.create_user(
        username="user2", email="user2@gmail.com", password="pass12345"
    )
    return user1, user2

def InitProductVarients(product1, product2):
    varient1 = ProductVariant.objects.create(
        product=product1,
        MRP_price=100,
        selling_price=90,
        stock_quantity=10,
    )

    varient2 = ProductVariant.objects.create(
        product=product2,
        MRP_price=200,
        selling_price=190,
        stock_quantity=5,
    )

    return varient1, varient2
    


def InitCartItems(cart, varient1, varient2):

    item1 = CartItem.objects.create(
        cart=cart,
        product_variant=varient1,
        quantity=3,
    )

    item2 = CartItem.objects.create(
        cart=cart,
        product_variant=varient2,
        quantity=2,
    )

    return item1, item2




