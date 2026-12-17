def calculate_discount(cart):
    total = 0
    for item in cart:
        price = item["price"]
        if price >= 100:
            total += price * 0.9  # Apply 10% discount
        else:
            total += price
    return total
