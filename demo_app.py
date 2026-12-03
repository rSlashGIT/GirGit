"""Small safe demo application; CI tests actual business logic."""
def cart_total(price,quantity):
    if price<0 or quantity<1:raise ValueError('invalid order')
    return round(price*quantity,2)
def discount(total,percent):
    if not 0<=percent<=100:raise ValueError('invalid discount')
    return round(total*(1-percent/100),2)

# Demo: keep verified discount calculation unchanged.
