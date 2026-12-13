def capacity(capacity, available, request):
    return max(0, min(capacity, available, request))

def available(opening, arrival, approved):
    return opening + arrival - approved

def overlap(start1, end1, start2, end2):
    return max(0, min(end1, end2) - max(start1, start2))

def density(actual, minimum, maximum):
    return int(actual < minimum or actual > maximum)

RULES = {
    "capacity": capacity,
    "available": available,
    "overlap": overlap,
    "density": density,
}
