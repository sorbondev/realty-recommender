"""Наполнение базы демонстрационными данными.

Создаёт каталог объектов недвижимости (Москва), пользователей и историю
просмотров, чтобы рекомендательный движок имел данные для обучения.
Запуск: python -m app.seed
"""
import random

from app.database import Base, SessionLocal, engine
from app import models

random.seed(42)

DISTRICTS: list[tuple] = [
    ("Хамовники", 55.7281, 37.5870, "Парк культуры"),
    ("Арбат", 55.7494, 37.5910, "Смоленская"),
    ("Тверской", 55.7649, 37.6049, "Тверская"),
    ("Замоскворечье", 55.7370, 37.6290, "Новокузнецкая"),
    ("Пресненский", 55.7600, 37.5700, "Краснопресненская"),
    ("Басманный", 55.7660, 37.6700, "Курская"),
    ("Якиманка", 55.7330, 37.6120, "Октябрьская"),
    ("Сокольники", 55.7890, 37.6790, "Сокольники"),
]
TYPES: list[str] = ["flat", "room", "house", "commercial"]
STREETS: list[str] = ["ул. Льва Толстого", "Гоголевский б-р", "ул. Большая Никитская",
                      "Пятницкая ул.", "Малая Бронная", "ул. Покровка", "Ленинский пр-т"]


def run() -> None:
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        # --- Объекты недвижимости ---
        props: list[models.Property] = []
        for i in range(40):
            d: tuple = random.choice(DISTRICTS)
            ptype: str = random.choices(TYPES, weights=[0.6, 0.15, 0.1, 0.15])[0]
            deal: str = random.choices(["rent", "sale"], weights=[0.7, 0.3])[0]
            rooms: int = random.randint(1, 4)
            area: float = round(random.uniform(25, 120), 1)
            base: float = 45000 if deal == "rent" else 12_000_000
            price: float = round(base * (0.6 + 0.5 * rooms) * random.uniform(0.8, 1.4), -3)
            prop: models.Property = models.Property(
                title=f"{rooms}-комн. {('квартира' if ptype=='flat' else ptype)}, {area} м², {d[0]}",
                description=f"Объект в районе {d[0]}, рядом метро {d[3]}. "
                            f"{'Аренда' if deal=='rent' else 'Продажа'}.",
                deal_type=deal, property_type=ptype, price=price, rooms=rooms, area=area,
                floor=random.randint(1, 16),
                city="Москва", address=f"{random.choice(STREETS)}, {random.randint(1, 40)}",
                latitude=round(d[1] + random.uniform(-0.01, 0.01), 6),
                longitude=round(d[2] + random.uniform(-0.01, 0.01), 6),
                metro=d[3],
            )
            db.add(prop)
            props.append(prop)
        db.commit()
        for p in props:
            db.refresh(p)

        # --- Пользователи ---
        names: list[str] = ["Иван Петров", "Анна Смирнова", "Олег Кузнецов", "Мария Орлова",
                            "Дмитрий Лебедев", "Елена Соколова"]
        users: list[models.User] = []
        for n in names:
            u: models.User = models.User(name=n, email=n.split()[0].lower() + "@example.com")
            db.add(u)
            users.append(u)
        db.commit()
        for u in users:
            db.refresh(u)

        # --- История просмотров (с «вкусами»: каждый тяготеет к своему типу) ---
        for u in users:
            liked_type: str = random.choice(TYPES)
            for _ in range(random.randint(5, 12)):
                pool: list[models.Property] = [
                    p for p in props if p.property_type == liked_type
                ] or props
                p = random.choice(pool)
                db.add(models.ViewHistory(user_id=u.id, property_id=p.id,
                                          weight=random.choice([1.0, 1.0, 2.0])))
            for p in random.sample([p for p in props if p.property_type == liked_type] or props,
                                   k=min(2, len(props))):
                db.add(models.Favorite(user_id=u.id, property_id=p.id))
        db.commit()
        print(f"Готово: {len(props)} объектов, {len(users)} пользователей, история создана.")
    finally:
        db.close()


if __name__ == "__main__":
    run()
