"""The record every part of the project agrees on."""
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Product:
    sku: str
    name: str
    brand: str
    category: str
    price: float
    rating: float
    review_count: int
    stock_qty: int
    colour: str
    listed_on: str
    url: str
