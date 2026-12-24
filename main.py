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

import json
import xml.etree.ElementTree as ET
from pathlib import Path

def save_json(menu: Menu, path: Path) -> None:
    data = [{"name": d.name, "price": str(d.price), "category": d.category,
             "ingredients": [{"name": i.name, "quantity": i.quantity} for i in d.ingredients]}
            for d in menu.dishes]
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

def load_json(path: Path) -> Menu:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        dishes = [Dish(row["name"], Decimal(row["price"]), row["category"],
                       [Ingredient(i["name"], float(i["quantity"])) for i in row["ingredients"]])
                  for row in data]
        return Menu(dishes)
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise RestaurantError(f"Не удалось загрузить JSON: {error}") from error

def save_xml(menu: Menu, path: Path) -> None:
    root = ET.Element("menu")
    for dish in menu.dishes:
        node = ET.SubElement(root, "dish", name=dish.name, price=str(dish.price), category=dish.category)
        for ingredient in dish.ingredients:
            ET.SubElement(node, "ingredient", name=ingredient.name, quantity=str(ingredient.quantity))
    ET.ElementTree(root).write(path, encoding="utf-8", xml_declaration=True)

if __name__ == "__main__":
    restaurant = Restaurant("Учебный ресторан", "Москва")
    service = RestaurantService(restaurant)
    dish = Dish("Борщ", Decimal("350"), "Первое", [Ingredient("Свёкла", 0.2)])
    service.add_dish(dish)
    order = service.create_order([OrderItem(dish, 2)])
    print(f"Заказ №{order.number}; сумма: {service.order_total(order)} руб.")
    save_json(restaurant.menu, Path("menu.json"))
    save_xml(restaurant.menu, Path("menu.xml"))
