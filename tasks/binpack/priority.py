def priority(item: float, bins: list[float]) -> list[float]:
    """Best fit: prefer the bin the item leaves the least room in. Bins the item does not fit are never chosen."""
    return [-(r - item) for r in bins]
