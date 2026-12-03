import pytest
from demo_app import cart_total,discount
def test_cart():assert cart_total(10,3)==30
def test_discount():assert discount(100,10)==90
def test_invalid():
    with pytest.raises(ValueError):cart_total(-1,2)
