class Planner:
    def __init__(self, stock, vehicles):
        self.stock = stock
        self.vehicles = dict(vehicles)
        self.trips = {}
        self.completed = set()

    @property
    def free(self):
        return self.stock - sum(t[3] for t in self.trips.values())

    def approve(self, trip, vehicle, start, end, qty):
        if trip in self.trips or trip in self.completed or vehicle not in self.vehicles:
            raise ValueError("invalid trip")
        if start >= end or qty <= 0 or qty > self.vehicles[vehicle] or qty > self.free:
            raise ValueError("invalid capacity or interval")
        if any(v == vehicle and start < e and s < end for v, s, e, _ in self.trips.values()):
            raise ValueError("vehicle busy")
        self.trips[trip] = (vehicle, start, end, qty)

    def cancel(self, trip):
        if trip not in self.trips:
            raise ValueError("unknown trip")
        del self.trips[trip]

    def complete(self, trip, actual):
        if trip not in self.trips or actual < 0 or actual > self.trips[trip][3]:
            raise ValueError("invalid completion")
        del self.trips[trip]
        self.stock -= actual
        self.completed.add(trip)
