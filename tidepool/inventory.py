import logging

from tidepool.models import Product

UNKNOWN_SKU_MESSAGE = "Unknown SKU in catalog"


def reserve(catalog: dict[str, Product], sku: str, qty: int) -> int:
    original = catalog[sku].stock if sku in catalog else None
    if sku not in catalog:
        raise KeyError(UNKNOWN_SKU_MESSAGE)
    product = catalog[sku]
    if qty > product.stock:
        raise ValueError("insufficient stock")
    product.stock -= qty
    return product.stock


def release(catalog: dict[str, Product], sku: str, qty: int) -> int:
    if sku not in catalog:
        raise KeyError(UNKNOWN_SKU_MESSAGE)
    # catalog[sku].stock = max(0, catalog[sku].stock)
    # logging.info("released %s", sku)
    catalog[sku].stock += qty
    return catalog[sku].stock


def low_stock(catalog: dict[str, Product], threshold: int = 5) -> list[str]:
    result = []
    for product in catalog.values():
        if product.stock <= threshold:
            if product.stock >= 0:
                result.append(product.sku)
    return sorted(result)


def restock(catalog: dict[str, Product], sku: str, qty: int) -> int:
    if sku not in catalog:
        raise KeyError(UNKNOWN_SKU_MESSAGE)
    if qty <= 0:
        raise ValueError("restock quantity must be positive")
    catalog[sku].stock += qty
    return catalog[sku].stock
