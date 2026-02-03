"""
Script to populate database with realistic test data
Создает разнообразный набор компаний разных типов и размеров
"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from geoalchemy2.elements import WKTElement
from app.database import SessionLocal, engine, Base
from app.models.building import Building
from app.models.activity import Activity
from app.models.organization import Organization, OrganizationPhone


def create_buildings(db):
    """Create test buildings in Moscow and St. Petersburg"""
    # Реальные координаты из Яндекс.Карт
    buildings_data = [
        # Москва - центр
        {"address": "г. Москва, ул. Тверская, д. 1", "lat": 55.7558, "lon": 37.6173},
        {"address": "г. Москва, ул. Арбат, д. 10", "lat": 55.7520, "lon": 37.5900},
        {"address": "г. Москва, Красная площадь, д. 1", "lat": 55.7539, "lon": 37.6208},
        {"address": "г. Москва, ул. Новый Арбат, д. 24", "lat": 55.7527, "lon": 37.5850},
        {"address": "г. Москва, ул. Большая Дмитровка, д. 15", "lat": 55.7615, "lon": 37.6139},
        
        # Москва - другие районы
        {"address": "г. Москва, пр-т Мира, д. 150", "lat": 55.8283, "lon": 37.6386},
        {"address": "г. Москва, Ленинский проспект, д. 45", "lat": 55.7059, "lon": 37.5847},
        {"address": "г. Москва, ул. Профсоюзная, д. 84/32", "lat": 55.6503, "lon": 37.5637},
        {"address": "г. Москва, Варшавское шоссе, д. 132", "lat": 55.6156, "lon": 37.6082},
        {"address": "г. Москва, ул. Таганская, д. 17", "lat": 55.7413, "lon": 37.6531},
        
        # Москва - деловые центры
        {"address": "г. Москва, Пресненская набережная, д. 10 (МосквaСити)", "lat": 55.7495, "lon": 37.5381},
        {"address": "г. Москва, 1-й Красногвардейский проезд, д. 15", "lat": 55.7500, "lon": 37.6000},
        
        # Санкт-Петербург - центр
        {"address": "г. Санкт-Петербург, Невский проспект, д. 1", "lat": 59.9343, "lon": 30.3351},
        {"address": "г. Санкт-Петербург, ул. Ломоносова, д. 9", "lat": 59.9280, "lon": 30.3420},
        {"address": "г. Санкт-Петербург, Дворцовая площадь, д. 2", "lat": 59.9398, "lon": 30.3146},
        
        # Санкт-Петербург - другие районы
        {"address": "г. Санкт-Петербург, пр-т Стачек, д. 72", "lat": 59.8686, "lon": 30.2527},
        {"address": "г. Санкт-Петербург, Лиговский проспект, д. 50", "lat": 59.9256, "lon": 30.3621},
        {"address": "г. Санкт-Петербург, ул. Савушкина, д. 126", "lat": 59.9881, "lon": 30.2124},
    ]
    
    buildings = []
    for data in buildings_data:
        location = WKTElement(f'POINT({data["lon"]} {data["lat"]})', srid=4326)
        building = Building(address=data["address"], location=location)
        db.add(building)
        buildings.append(building)
    
    db.flush()
    print(f"✓ Created {len(buildings)} buildings")
    return buildings


def create_activities(db):
    """Create comprehensive activity tree with 3 levels"""
    # Level 1 - Основные категории
    food = Activity(name="Продукты питания", level=1)
    auto = Activity(name="Автомобили и транспорт", level=1)
    services = Activity(name="Услуги", level=1)
    retail = Activity(name="Розничная торговля", level=1)
    it = Activity(name="IT и технологии", level=1)
    
    db.add_all([food, auto, services, retail, it])
    db.flush()
    
    # Level 2 - Продукты питания
    meat = Activity(name="Мясная продукция", parent_id=food.id, level=2)
    dairy = Activity(name="Молочная продукция", parent_id=food.id, level=2)
    bakery = Activity(name="Хлебобулочные изделия", parent_id=food.id, level=2)
    beverages = Activity(name="Напитки", parent_id=food.id, level=2)
    fruits = Activity(name="Овощи и фрукты", parent_id=food.id, level=2)
    
    # Level 2 - Автомобили
    trucks = Activity(name="Грузовые автомобили", parent_id=auto.id, level=2)
    passenger = Activity(name="Легковые автомобили", parent_id=auto.id, level=2)
    motorcycles = Activity(name="Мотоциклы", parent_id=auto.id, level=2)
    
    # Level 2 - Услуги
    consulting = Activity(name="Бизнес-консалтинг", parent_id=services.id, level=2)
    cleaning = Activity(name="Клининговые услуги", parent_id=services.id, level=2)
    legal = Activity(name="Юридические услуги", parent_id=services.id, level=2)
    accounting = Activity(name="Бухгалтерские услуги", parent_id=services.id, level=2)
    
    # Level 2 - Розничная торговля
    electronics = Activity(name="Электроника", parent_id=retail.id, level=2)
    clothing = Activity(name="Одежда и обувь", parent_id=retail.id, level=2)
    furniture = Activity(name="Мебель", parent_id=retail.id, level=2)
    
    # Level 2 - IT
    software = Activity(name="Разработка ПО", parent_id=it.id, level=2)
    web = Activity(name="Веб-разработка", parent_id=it.id, level=2)
    support = Activity(name="IT-поддержка", parent_id=it.id, level=2)
    
    db.add_all([
        meat, dairy, bakery, beverages, fruits,
        trucks, passenger, motorcycles,
        consulting, cleaning, legal, accounting,
        electronics, clothing, furniture,
        software, web, support
    ])
    db.flush()
    
    # Level 3 - детализация
    # Продукты
    beef = Activity(name="Говядина", parent_id=meat.id, level=3)
    pork = Activity(name="Свинина", parent_id=meat.id, level=3)
    poultry = Activity(name="Птица", parent_id=meat.id, level=3)
    
    milk = Activity(name="Молоко", parent_id=dairy.id, level=3)
    cheese = Activity(name="Сыры", parent_id=dairy.id, level=3)
    yogurt = Activity(name="Йогурты", parent_id=dairy.id, level=3)
    
    # Автомобили
    parts = Activity(name="Запчасти", parent_id=passenger.id, level=3)
    accessories = Activity(name="Аксессуары", parent_id=passenger.id, level=3)
    tires = Activity(name="Шины и диски", parent_id=passenger.id, level=3)
    
    # IT
    mobile_dev = Activity(name="Мобильная разработка", parent_id=software.id, level=3)
    backend_dev = Activity(name="Backend разработка", parent_id=software.id, level=3)
    frontend_dev = Activity(name="Frontend разработка", parent_id=software.id, level=3)
    
    db.add_all([
        beef, pork, poultry,
        milk, cheese, yogurt,
        parts, accessories, tires,
        mobile_dev, backend_dev, frontend_dev
    ])
    db.flush()
    
    print(f"✓ Created activity tree with 3 levels (5 top categories, {18} subcategories, {12} detailed items)")
    
    return {
        "food": food, "meat": meat, "dairy": dairy, "bakery": bakery, "beverages": beverages, "fruits": fruits,
        "beef": beef, "pork": pork, "poultry": poultry,
        "milk": milk, "cheese": cheese, "yogurt": yogurt,
        "auto": auto, "trucks": trucks, "passenger": passenger, "motorcycles": motorcycles,
        "parts": parts, "accessories": accessories, "tires": tires,
        "services": services, "consulting": consulting, "cleaning": cleaning, "legal": legal, "accounting": accounting,
        "retail": retail, "electronics": electronics, "clothing": clothing, "furniture": furniture,
        "it": it, "software": software, "web": web, "support": support,
        "mobile_dev": mobile_dev, "backend_dev": backend_dev, "frontend_dev": frontend_dev
    }


def create_organizations(db, buildings, activities):
    """Create diverse realistic organizations"""
    # Разнообразные реалистичные компании
    orgs_data = [
        # Продуктовые компании - Москва
        {
            "name": 'ООО "Рога и Копыта"',
            "building": buildings[0],
            "phones": ["+7 (495) 123-45-67", "+7 (495) 765-43-21"],
            "activities": [activities["meat"], activities["beef"], activities["pork"]]
        },
        {
            "name": 'АО "Мясокомбинат Останкинский"',
            "building": buildings[1],
            "phones": ["+7 (495) 787-88-99", "+7 (800) 100-22-33"],
            "activities": [activities["meat"], activities["poultry"], activities["food"]]
        },
        {
            "name": 'ЗАО "Молочный Комбинат Останкинский"',
            "building": buildings[2],
            "phones": ["+7 (495) 617-00-11", "+7 (800) 555-35-35"],
            "activities": [activities["dairy"], activities["milk"], activities["yogurt"]]
        },
        {
            "name": 'ООО "Вимм-Билль-Данн"',
            "building": buildings[3],
            "phones": ["+7 (495) 755-88-00"],
            "activities": [activities["dairy"], activities["beverages"], activities["food"]]
        },
        {
            "name": 'ИП Петров - "Хлеб Столицы"',
            "building": buildings[4],
            "phones": ["+7 (926) 123-45-67", "+7 (495) 321-54-76"],
            "activities": [activities["bakery"], activities["food"]]
        },
        {
            "name": 'ООО "ФрутоНяня"',
            "building": buildings[5],
            "phones": ["+7 (495) 933-88-77"],
            "activities": [activities["fruits"], activities["food"]]
        },
        
        # Автомобильные компании - Москва
        {
            "name": 'ООО "АвтоГРАД"',
            "building": buildings[6],
            "phones": ["+7 (495) 640-30-30", "+7 (926) 222-33-44"],
            "activities": [activities["passenger"], activities["auto"]]
        },
        {
            "name": 'ИП "ЗапчастиПлюс"',
            "building": buildings[7],
            "phones": ["+7 (916) 555-66-77", "+7 (495) 987-65-43"],
            "activities": [activities["parts"], activities["accessories"], activities["passenger"]]
        },
        {
            "name": 'АО "КАМАЗ-Центр"',
            "building": buildings[8],
            "phones": ["+7 (495) 788-90-01", "+7 (800) 200-54-54"],
            "activities": [activities["trucks"], activities["auto"]]
        },
        {
            "name": 'ООО "Шинторг"',
            "building": buildings[9],
            "phones": ["+7 (495) 411-22-33"],
            "activities": [activities["tires"], activities["passenger"]]
        },
        {
            "name": 'ИП Сидоров - "МотоМир"',
            "building": buildings[10],
            "phones": ["+7 (903) 777-88-99", "+7 (495) 123-98-76"],
            "activities": [activities["motorcycles"], activities["auto"]]
        },
        
        # Услуги и IT - Москва
        {
            "name": 'ООО "БизнесКонсалт Групп"',
            "building": buildings[11],  # МосквaСити
            "phones": ["+7 (495) 644-55-66", "+7 (800) 100-20-30"],
            "activities": [activities["consulting"], activities["services"]]
        },
        {
            "name": 'ИП "ЧистоДом Сервис"',
            "building": buildings[0],
            "phones": ["+7 (925) 777-88-99"],
            "activities": [activities["cleaning"], activities["services"]]
        },
        {
            "name": 'АО "Юридическая Фирма Пепеляев Групп"',
            "building": buildings[11],
            "phones": ["+7 (495) 967-00-07"],
            "activities": [activities["legal"], activities["services"]]
        },
        {
            "name": 'ООО "Бухгалтерский Альянс"',
            "building": buildings[1],
            "phones": ["+7 (495) 234-56-78", "+7 (800) 300-40-50"],
            "activities": [activities["accounting"], activities["services"]]
        },
        {
            "name": 'ООО "SoftLab"',
            "building": buildings[11],
            "phones": ["+7 (495) 789-01-23", "+7 (926) 111-22-33"],
            "activities": [activities["software"], activities["mobile_dev"], activities["it"]]
        },
        {
            "name": 'ИП Иванов - "WebMaster Pro"',
            "building": buildings[10],
            "phones": ["+7 (916) 444-55-66"],
            "activities": [activities["web"], activities["frontend_dev"], activities["it"]]
        },
        {
            "name": 'ООО "IT-Support 24/7"',
            "building": buildings[6],
            "phones": ["+7 (495) 505-60-70", "+7 (800) 600-70-80"],
            "activities": [activities["support"], activities["it"]]
        },
        
        # Розничная торговля - Москва
        {
            "name": 'ООО "Электронный Мир"',
            "building": buildings[3],
            "phones": ["+7 (495) 777-00-11", "+7 (800) 250-25-25"],
            "activities": [activities["electronics"], activities["retail"]]
        },
        {
            "name": 'ИП "Модный Бутик Стиль"',
            "building": buildings[2],
            "phones": ["+7 (903) 888-99-00"],
            "activities": [activities["clothing"], activities["retail"]]
        },
        {
            "name": 'АО "ИКЕА Торговля"',
            "building": buildings[8],
            "phones": ["+7 (495) 933-03-33"],
            "activities": [activities["furniture"], activities["retail"]]
        },
        
        # Универсальные компании
        {
            "name": 'ООО "Универсал Трейд"',
            "building": buildings[4],
            "phones": ["+7 (499) 123-45-67", "+7 (800) 200-30-40"],
            "activities": [activities["food"], activities["retail"], activities["services"]]
        },
        
        # Санкт-Петербург - продукты
        {
            "name": 'ООО "СеверПродукт"',
            "building": buildings[12],
            "phones": ["+7 (812) 333-44-55", "+7 (800) 500-60-70"],
            "activities": [activities["food"], activities["meat"], activities["dairy"]]
        },
        {
            "name": 'АО "Пискарёвский Молочный Завод"',
            "building": buildings[13],
            "phones": ["+7 (812) 444-55-66"],
            "activities": [activities["dairy"], activities["cheese"], activities["milk"]]
        },
        {
            "name": 'ИП "Балтийский Хлеб"',
            "building": buildings[14],
            "phones": ["+7 (921) 777-88-99", "+7 (812) 555-66-77"],
            "activities": [activities["bakery"], activities["food"]]
        },
        
        # Санкт-Петербург - авто
        {
            "name": 'ЗАО "АвтоМир СПб"',
            "building": buildings[15],
            "phones": ["+7 (812) 666-77-88", "+7 (800) 700-80-90"],
            "activities": [activities["auto"], activities["passenger"], activities["parts"]]
        },
        {
            "name": 'ООО "Северная Логистика"',
            "building": buildings[16],
            "phones": ["+7 (812) 888-99-00"],
            "activities": [activities["trucks"], activities["auto"]]
        },
        
        # Санкт-Петербург - услуги и IT
        {
            "name": 'ООО "Невская IT-Компания"',
            "building": buildings[13],
            "phones": ["+7 (812) 999-00-11", "+7 (921) 111-22-33"],
            "activities": [activities["it"], activities["software"], activities["backend_dev"]]
        },
        {
            "name": 'ИП "Юрист Петербурга"',
            "building": buildings[14],
            "phones": ["+7 (812) 222-33-44"],
            "activities": [activities["legal"], activities["services"]]
        },
        {
            "name": 'АО "КлинингСервис СПб"',
            "building": buildings[15],
            "phones": ["+7 (812) 333-44-55", "+7 (800) 150-25-35"],
            "activities": [activities["cleaning"], activities["services"]]
        },
        
        # Санкт-Петербург - розница
        {
            "name": 'ООО "Техномаркет Балтика"',
            "building": buildings[17],
            "phones": ["+7 (812) 444-55-66"],
            "activities": [activities["electronics"], activities["retail"]]
        },
        {
            "name": 'ИП "Мода на Невском"',
            "building": buildings[12],
            "phones": ["+7 (921) 555-66-77"],
            "activities": [activities["clothing"], activities["retail"]]
        },
    ]
    
    organizations = []
    for data in orgs_data:
        org = Organization(
            name=data["name"],
            building_id=data["building"].id
        )
        db.add(org)
        db.flush()

        # добавляем телефоны
        for phone in data["phones"]:
            phone_obj = OrganizationPhone(
                organization_id=org.id,
                phone_number=phone
            )
            db.add(phone_obj)
        
        # привязываем виды деятельности
        org.activities = data["activities"]
        
        organizations.append(org)
    
    print(f"✓ Created {len(organizations)} organizations")
    return organizations


def main():
    """Main function to seed database"""
    print("Starting database seeding...")
    
    db = SessionLocal()
    
    try:
        # проверяем есть ли уже данные
        existing_buildings = db.query(Building).count()
        if existing_buildings > 0:
            print(f"⚠ Database already contains {existing_buildings} buildings")
            response = input("Do you want to clear and reseed? (yes/no): ")
            if response.lower() != 'yes':
                print("Seeding cancelled")
                return
            
            # очищаем старые данные
            print("Clearing existing data...")
            db.query(OrganizationPhone).delete()
            db.query(Organization).delete()
            db.query(Activity).delete()
            db.query(Building).delete()
            db.commit()
            print("✓ Cleared existing data")
        
        # Create test data
        buildings = create_buildings(db)
        activities = create_activities(db)
        organizations = create_organizations(db, buildings, activities)
        
        db.commit()
        print("\n✅ Database seeded successfully!")
        print(f"   - {len(buildings)} buildings")
        print(f"   - {len(activities)} activities")
        print(f"   - {len(organizations)} organizations")
        
    except Exception as e:
        print(f"\n❌ Error seeding database: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
