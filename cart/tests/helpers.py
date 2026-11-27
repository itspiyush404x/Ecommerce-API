from user.models import User
from cart.models import CartItem

from Catalog.tests.helpers import InitProducts
from Catalog.models import ProductVariant


def InitUsers():
    user1 = User.objects.create_user(
        username="user1", email="user1@gmail.com", password="pass12345", phone=1234567890
    )
    user2 = User.objects.create_user(
        username="user2", email="user2@gmail.com", password="pass12345"
    )
    return user1, user2

def InitProductVarients():
    product1, product2 = InitProducts()

    varient1 = ProductVariant.objects.create(
        product=product1,
        price=1,
        stock_quantity=10,
    )

    


def InitCartItems(cart):

    item1 = CartItem.objects.create(
        cart=cart,
        product_variant=product1,
        quantity=3,
    )

    item2 = CartItem.objects.create(
        cart=cart,
        product_variant=product2,
        quantity=2,
    )


