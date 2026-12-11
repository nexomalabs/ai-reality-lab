"""Receipt: turns an Order into the text the customer sees.

Layer 3 of the coupons stack. Only formatting: no prices are calculated here.
"""


def money(cents):
    return f"{cents / 100:,.2f}"


def receipt(cart, order, store="Demo Shop", currency="USD", width=32):
    lines = [f"{store} ({currency})", "-" * width]
    for name, price, qty in cart:
        lines.append(_row(f"{name} {qty} x {money(price)}", money(price * qty), width))
    lines.append("-" * width)
    lines.append(_row("Subtotal", money(order.subtotal), width))
    if order.saving:
        lines.append(_row(order.saving_label, "-" + money(order.saving), width))
    lines.append(_row("Tax 8%", "+" + money(order.tax), width))
    lines.append(_row("TOTAL", money(order.total), width))
    if order.note:
        lines.append("")
        lines.append(f"Note: {order.note}")
    return "\n".join(lines)


def _row(left, right, width):
    gap = max(1, width - len(left) - len(right))
    return left + " " * gap + right
