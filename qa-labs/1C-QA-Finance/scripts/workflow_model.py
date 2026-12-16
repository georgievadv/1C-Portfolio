class Ledger:
    def __init__(self, opening):
        self.opening = opening
        self.entries = {}

    @property
    def balance(self):
        return self.opening + sum(self.entries.values())

    def post(self, key, amount):
        if not amount:
            raise ValueError("zero amount")
        if key in self.entries:
            if self.entries[key] != amount:
                raise ValueError("conflicting duplicate")
            return False
        self.entries[key] = amount
        return True

    def reverse(self, original, reversal):
        if original not in self.entries or original.startswith("REV:") or reversal != "REV:" + original:
            raise ValueError("invalid reversal")
        return self.post(reversal, -self.entries[original])

    def reconcile(self, actual):
        return actual - self.balance
