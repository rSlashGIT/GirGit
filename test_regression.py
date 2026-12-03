import pytest
from demo_app import cart_total,discount
@pytest.mark.parametrize('price,qty,expected',[(1.25,3,3.75),(0,1,0),(999.99,2,1999.98)])
def test_cart_edges(price,qty,expected):assert cart_total(price,qty)==expected
@pytest.mark.parametrize('percent,expected',[(0,100),(100,0),(50,50)])
def test_discount_edges(percent,expected):assert discount(100,percent)==expected
