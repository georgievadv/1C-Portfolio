class Warehouse:
    def __init__(self, stock):
        self.stock = stock
        self.orders = {}
        self.shipped = {}
        self.returned = {}

    @property
    def free(self):
        return self.stock - sum(self.orders.values())

    def reserve(self, order, qty):
        if order in self.orders or order in self.shipped or qty <= 0 or qty > self.free:
            raise ValueError("invalid reserve")
        self.orders[order] = qty

    def ship(self, order, qty):
        if qty <= 0 or qty > self.orders.get(order, 0):
            raise ValueError("invalid shipment")
        self.orders[order] -= qty
        self.stock -= qty
        self.shipped[order] = self.shipped.get(order, 0) + qty

    def cancel(self, order):
        if order not in self.orders:
            raise ValueError("unknown order")
        del self.orders[order]

    def return_goods(self, order, qty):
        if qty <= 0 or qty > self.shipped.get(order, 0) - self.returned.get(order, 0):
            raise ValueError("invalid return")
        self.stock += qty
        self.returned[order] = self.returned.get(order, 0) + qty
