def reserve(stock, reserved, demand):
    return max(0, min(demand, stock - reserved))

def shipment(stock, own, demand, shipped):
    return max(0, min(stock, own, demand - shipped))

def return_limit(sold, returned, requested):
    return max(0, min(requested, sold - returned))

def transfer(source, destination, qty):
    return (source - max(0, min(source, qty))) + (destination + max(0, min(source, qty)))

RULES = {
    "reserve": reserve,
    "shipment": shipment,
    "return_limit": return_limit,
    "transfer": transfer,
}
