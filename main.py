from dataclasses import dataclass, field
from decimal import Decimal
from enum import Enum

class OrderStatus(Enum):
    NEW = "Новый"
    PREPARING = "Готовится"
    READY = "Готов"
    CLOSED = "Закрыт"

@dataclass
class Ingredient:
    name: str
    quantity: float

@dataclass
class Dish:
    name: str
    price: Decimal
    category: str
    ingredients: list[Ingredient] = field(default_factory=list)

@dataclass
class Menu:
    dishes: list[Dish] = field(default_factory=list)

@dataclass
class RestaurantTable:
    number: int
    seats: int
    occupied: bool = False

@dataclass
class Customer:
    name: str
    phone: str

@dataclass
class Reservation:
    customer: Customer
    table: RestaurantTable
    date_time: str

@dataclass
class Employee:
    name: str
    position: str

@dataclass
class OrderItem:
    dish: Dish
    quantity: int

@dataclass
class Order:
    number: int
    items: list[OrderItem] = field(default_factory=list)
    status: OrderStatus = OrderStatus.NEW

@dataclass
class Payment:
    order_number: int
    amount: Decimal
    method: str

@dataclass
class Restaurant:
    name: str
    address: str
    menu: Menu = field(default_factory=Menu)

class RestaurantError(Exception):
    """Ошибка предметной области ресторана."""

class RestaurantService:
    def __init__(self, restaurant: Restaurant):
        self.restaurant = restaurant
        self.orders: dict[int, Order] = {}
        self.next_order = 1

    def add_dish(self, dish: Dish) -> None:
        if dish.price <= 0 or any(d.name == dish.name for d in self.restaurant.menu.dishes):
            raise RestaurantError("Цена должна быть положительной, название уникальным")
        self.restaurant.menu.dishes.append(dish)

    def update_dish(self, name: str, replacement: Dish) -> None:
        for index, dish in enumerate(self.restaurant.menu.dishes):
            if dish.name == name:
                self.restaurant.menu.dishes[index] = replacement
                return
        raise RestaurantError("Блюдо не найдено")

    def delete_dish(self, name: str) -> None:
        for dish in self.restaurant.menu.dishes:
            if dish.name == name:
                self.restaurant.menu.dishes.remove(dish)
                return
        raise RestaurantError("Блюдо не найдено")

    def create_order(self, items: list[OrderItem]) -> Order:
        if not items or any(item.quantity <= 0 for item in items):
            raise RestaurantError("Заказ должен содержать блюда с количеством больше нуля")
        order = Order(self.next_order, items)
        self.orders[order.number] = order
        self.next_order += 1
        return order

    def order_total(self, order: Order) -> Decimal:
        return sum((item.dish.price * item.quantity for item in order.items), Decimal("0"))
