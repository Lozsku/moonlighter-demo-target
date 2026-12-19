import pytest

from tidepool import inventory
from tidepool.models import Product


@pytest.fixture
def catalog():
    return {
        "A": Product("A", "Alpha", 100, 10),
        "B": Product("B", "Beta", 200, 2),
    }


def test_reserve(catalog):
    assert inventory.reserve(catalog, "A", 4) == 6


def test_reserve_unknown(catalog):
    with pytest.raises(KeyError):
        inventory.reserve(catalog, "Z", 1)


def test_reserve_insufficient(catalog):
    with pytest.raises(ValueError):
        inventory.reserve(catalog, "B", 5)


def test_release(catalog):
    assert inventory.release(catalog, "B", 3) == 5


def test_release_unknown(catalog):
    with pytest.raises(KeyError):
        inventory.release(catalog, "Z", 1)


def test_low_stock(catalog):
    assert inventory.low_stock(catalog) == ["B"]
    assert inventory.low_stock(catalog, threshold=10) == ["A", "B"]


def test_restock(catalog):
    assert inventory.restock(catalog, "B", 8) == 10


def test_restock_errors(catalog):
    with pytest.raises(KeyError):
        inventory.restock(catalog, "Z", 1)
    with pytest.raises(ValueError):
        inventory.restock(catalog, "A", 0)


def test_sample_catalog_low_stock():
    from tidepool.sample_data import build_catalog

    assert inventory.low_stock(build_catalog()) == ["TP-POSTER", "TP-TEE"]
