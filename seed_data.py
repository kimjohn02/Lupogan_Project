"""
TechServe POS — Sample Data Seeder
Inserts realistic sample data for a Computer Parts & Services shop.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database.db import init_db, get_session
from models.user import User
from models.product import Product
from models.customer import Customer
from models.service import Service, ServiceJob
from models.transaction import Transaction, TransactionItem
from datetime import datetime, timedelta
import bcrypt

init_db()
session = get_session()

print("=== TechServe Sample Data Seeder ===\n")

# ─────────────────────────────────────────────────────────────
# 1. USERS
# ─────────────────────────────────────────────────────────────
print("Inserting users...")

users_data = [
    {"username": "admin",    "full_name": "Administrator",     "role": "admin",   "password": "admin123"},
    {"username": "cashier1", "full_name": "Maria Santos",      "role": "cashier", "password": "cashier123"},
    {"username": "cashier2", "full_name": "Jose Reyes",        "role": "cashier", "password": "cashier123"},
    {"username": "tech1",    "full_name": "Carlo Mendoza",     "role": "technician", "password": "tech123"},
]

for u in users_data:
    exists = session.query(User).filter_by(username=u["username"]).first()
    if not exists:
        hashed = bcrypt.hashpw(u["password"].encode(), bcrypt.gensalt()).decode()
        session.add(User(
            username=u["username"], password_hash=hashed,
            full_name=u["full_name"], role=u["role"], is_active=True
        ))
        print(f"  + User: {u['username']} ({u['role']})")
    else:
        print(f"  ~ Skipped (exists): {u['username']}")

session.commit()

# ─────────────────────────────────────────────────────────────
# 2. PRODUCTS (Computer Parts)
# ─────────────────────────────────────────────────────────────
print("\nInserting products...")

products_data = [
    # CPUs
    {"name": "Intel Core i5-12400F", "category": "CPU", "brand": "Intel",
     "barcode": "CPU-I5-12400F", "price": 7500.00, "stock_quantity": 8, "reorder_level": 3,
     "description": "12th Gen, 6-Core, 12-Thread, 2.5GHz base"},
    {"name": "Intel Core i7-12700K", "category": "CPU", "brand": "Intel",
     "barcode": "CPU-I7-12700K", "price": 14500.00, "stock_quantity": 4, "reorder_level": 2,
     "description": "12th Gen, 12-Core, 20-Thread, 3.6GHz base"},
    {"name": "AMD Ryzen 5 5600X", "category": "CPU", "brand": "AMD",
     "barcode": "CPU-R5-5600X", "price": 9200.00, "stock_quantity": 6, "reorder_level": 3,
     "description": "6-Core, 12-Thread, 3.7GHz, AM4 socket"},
    {"name": "AMD Ryzen 7 5800X", "category": "CPU", "brand": "AMD",
     "barcode": "CPU-R7-5800X", "price": 13800.00, "stock_quantity": 3, "reorder_level": 2,
     "description": "8-Core, 16-Thread, 3.8GHz, AM4 socket"},

    # Motherboards
    {"name": "ASUS B660M-A D4", "category": "Motherboard", "brand": "ASUS",
     "barcode": "MB-ASUS-B660MA", "price": 5800.00, "stock_quantity": 5, "reorder_level": 2,
     "description": "Intel LGA1700, DDR4, Micro-ATX"},
    {"name": "MSI B550M PRO-VDH", "category": "Motherboard", "brand": "MSI",
     "barcode": "MB-MSI-B550M", "price": 4500.00, "stock_quantity": 4, "reorder_level": 2,
     "description": "AMD AM4, DDR4, Micro-ATX"},
    {"name": "Gigabyte B760M DS3H", "category": "Motherboard", "brand": "Gigabyte",
     "barcode": "MB-GB-B760M", "price": 5200.00, "stock_quantity": 3, "reorder_level": 2,
     "description": "Intel LGA1700, DDR4/DDR5, Micro-ATX"},

    # RAM
    {"name": "Kingston 8GB DDR4 3200MHz", "category": "RAM", "brand": "Kingston",
     "barcode": "RAM-KG-8GB-DD4", "price": 1299.00, "stock_quantity": 2, "reorder_level": 5,
     "description": "8GB DDR4 3200MHz, Value RAM"},
    {"name": "Kingston 16GB DDR4 3200MHz", "category": "RAM", "brand": "Kingston",
     "barcode": "RAM-KG-16GB-DD4", "price": 2299.00, "stock_quantity": 10, "reorder_level": 5,
     "description": "16GB DDR4 3200MHz, Value RAM"},
    {"name": "Corsair Vengeance 32GB DDR4", "category": "RAM", "brand": "Corsair",
     "barcode": "RAM-CR-32GB-DD4", "price": 4800.00, "stock_quantity": 4, "reorder_level": 3,
     "description": "32GB (2x16GB) DDR4 3600MHz, RGB"},
    {"name": "Team T-Force 16GB DDR5", "category": "RAM", "brand": "Team Group",
     "barcode": "RAM-TF-16GB-DD5", "price": 3500.00, "stock_quantity": 3, "reorder_level": 3,
     "description": "16GB DDR5 5200MHz"},

    # GPUs
    {"name": "NVIDIA RTX 4060 8GB", "category": "GPU", "brand": "NVIDIA",
     "barcode": "GPU-NV-RTX4060", "price": 18500.00, "stock_quantity": 3, "reorder_level": 2,
     "description": "8GB GDDR6, PCIe 4.0"},
    {"name": "NVIDIA RTX 3060 12GB", "category": "GPU", "brand": "NVIDIA",
     "barcode": "GPU-NV-RTX3060", "price": 14500.00, "stock_quantity": 2, "reorder_level": 2,
     "description": "12GB GDDR6, PCIe 4.0"},
    {"name": "AMD RX 6600 8GB", "category": "GPU", "brand": "AMD",
     "barcode": "GPU-AMD-RX6600", "price": 12000.00, "stock_quantity": 4, "reorder_level": 2,
     "description": "8GB GDDR6, PCIe 4.0"},

    # Storage
    {"name": "Samsung 870 EVO 500GB SSD", "category": "Storage", "brand": "Samsung",
     "barcode": "SSD-SAM-870-500", "price": 2499.00, "stock_quantity": 12, "reorder_level": 5,
     "description": "SATA III 2.5 inch SSD, 560MB/s read"},
    {"name": "Samsung 870 EVO 1TB SSD", "category": "Storage", "brand": "Samsung",
     "barcode": "SSD-SAM-870-1TB", "price": 4299.00, "stock_quantity": 7, "reorder_level": 3,
     "description": "SATA III 2.5 inch SSD, 560MB/s read"},
    {"name": "WD Blue 1TB HDD", "category": "Storage", "brand": "Western Digital",
     "barcode": "HDD-WD-BLUE-1TB", "price": 1999.00, "stock_quantity": 9, "reorder_level": 4,
     "description": "1TB 7200RPM 3.5 inch SATA HDD"},
    {"name": "Kingston NV2 500GB NVMe", "category": "Storage", "brand": "Kingston",
     "barcode": "NVME-KG-NV2-500", "price": 1799.00, "stock_quantity": 1, "reorder_level": 5,
     "description": "M.2 PCIe 4.0 NVMe SSD, 3500MB/s read"},

    # PSU
    {"name": "Corsair CV550 550W", "category": "PSU", "brand": "Corsair",
     "barcode": "PSU-CR-CV550", "price": 2800.00, "stock_quantity": 5, "reorder_level": 3,
     "description": "550W 80+ Bronze, Non-Modular"},
    {"name": "Seasonic Focus GX-650", "category": "PSU", "brand": "Seasonic",
     "barcode": "PSU-SS-GX650", "price": 5500.00, "stock_quantity": 3, "reorder_level": 2,
     "description": "650W 80+ Gold, Fully Modular"},

    # Cooling
    {"name": "DeepCool AK400 CPU Cooler", "category": "Cooling", "brand": "DeepCool",
     "barcode": "COOL-DP-AK400", "price": 1800.00, "stock_quantity": 6, "reorder_level": 3,
     "description": "Air cooler, 120mm fan, compatible Intel/AMD"},
    {"name": "NZXT Kraken 240mm AIO", "category": "Cooling", "brand": "NZXT",
     "barcode": "COOL-NZXT-240", "price": 5800.00, "stock_quantity": 2, "reorder_level": 2,
     "description": "240mm liquid cooler with RGB"},

    # Cases
    {"name": "Tecware Nexus M ATX Case", "category": "Case", "brand": "Tecware",
     "barcode": "CASE-TW-NEXUSM", "price": 1500.00, "stock_quantity": 4, "reorder_level": 2,
     "description": "Mid Tower ATX, Tempered Glass"},
    {"name": "Lian Li LANCOOL 216", "category": "Case", "brand": "Lian Li",
     "barcode": "CASE-LL-LC216", "price": 4200.00, "stock_quantity": 2, "reorder_level": 1,
     "description": "Mid Tower ATX, Dual 160mm fans included"},

    # Peripherals
    {"name": "Logitech G102 Gaming Mouse", "category": "Peripherals", "brand": "Logitech",
     "barcode": "PERI-LG-G102", "price": 850.00, "stock_quantity": 15, "reorder_level": 5,
     "description": "8000 DPI, 6 buttons, RGB"},
    {"name": "Redragon K552 Mechanical Keyboard", "category": "Peripherals", "brand": "Redragon",
     "barcode": "PERI-RD-K552", "price": 1299.00, "stock_quantity": 8, "reorder_level": 4,
     "description": "TKL, Red switches, RGB backlight"},
    {"name": "AOC 24G2 24-inch Monitor", "category": "Monitor", "brand": "AOC",
     "barcode": "MON-AOC-24G2", "price": 8500.00, "stock_quantity": 3, "reorder_level": 2,
     "description": "24 inch FHD IPS 144Hz 1ms"},

    # Cables & Accessories
    {"name": "SATA Data Cable", "category": "Cables & Accessories", "brand": "Generic",
     "barcode": "ACC-SATA-CABLE", "price": 79.00, "stock_quantity": 30, "reorder_level": 10,
     "description": "SATA III 6Gbps data cable, 50cm"},
    {"name": "Thermal Paste (Thermal Grizzly)", "category": "Cables & Accessories", "brand": "Thermal Grizzly",
     "barcode": "ACC-TG-PASTE", "price": 350.00, "stock_quantity": 20, "reorder_level": 8,
     "description": "Conductonaut Liquid Metal 1g"},
    {"name": "HDMI Cable 2m", "category": "Cables & Accessories", "brand": "Generic",
     "barcode": "ACC-HDMI-2M", "price": 199.00, "stock_quantity": 25, "reorder_level": 10,
     "description": "HDMI 2.0 4K@60Hz, 2 meters"},
]

for p in products_data:
    exists = session.query(Product).filter_by(barcode=p["barcode"]).first()
    if not exists:
        session.add(Product(**p))
        print(f"  + Product: {p['name']}")
    else:
        print(f"  ~ Skipped (exists): {p['name']}")

session.commit()

# ─────────────────────────────────────────────────────────────
# 3. CUSTOMERS
# ─────────────────────────────────────────────────────────────
print("\nInserting customers...")

customers_data = [
    {"name": "Juan Dela Cruz",    "phone": "09171234567", "email": "juan@gmail.com",     "address": "123 Rizal St., Manila"},
    {"name": "Maria Santos",      "phone": "09281234567", "email": "maria@yahoo.com",    "address": "456 Mabini Ave., Quezon City"},
    {"name": "Pedro Reyes",       "phone": "09391234567", "email": "pedro@outlook.com",  "address": "789 Bonifacio St., Makati"},
    {"name": "Ana Garcia",        "phone": "09471234567", "email": "ana.garcia@gmail.com","address": "321 Luna St., Pasig"},
    {"name": "Carlo Mendoza",     "phone": "09551234567", "email": "carlo@gmail.com",    "address": "654 Del Pilar St., Mandaluyong"},
    {"name": "Liza Villanueva",   "phone": "09661234567", "email": "liza.v@gmail.com",   "address": "987 Aguinaldo St., Taguig"},
    {"name": "Ramon Bautista",    "phone": "09771234567", "email": "ramon.b@yahoo.com",  "address": "147 Quezon Blvd., Caloocan"},
    {"name": "TechHub Solutions", "phone": "02-8123-4567","email": "info@techhub.ph",    "address": "Unit 5, IT Park, Cebu City"},
]

for c in customers_data:
    exists = session.query(Customer).filter_by(phone=c["phone"]).first()
    if not exists:
        session.add(Customer(**c))
        print(f"  + Customer: {c['name']}")
    else:
        print(f"  ~ Skipped (exists): {c['name']}")

session.commit()

# ─────────────────────────────────────────────────────────────
# 4. SERVICE TYPES
# ─────────────────────────────────────────────────────────────
print("\nInserting service types...")

services_data = [
    {"name": "OS Installation",         "description": "Fresh Windows 10/11 installation with drivers", "price": 500.00,  "duration_hours": 2.0},
    {"name": "Virus/Malware Removal",   "description": "Full system scan and malware removal",           "price": 350.00,  "duration_hours": 1.5},
    {"name": "PC Unit Cleaning",        "description": "Deep cleaning of PC components with air blower", "price": 250.00,  "duration_hours": 1.0},
    {"name": "Hardware Checkup",        "description": "Full hardware diagnostic and inspection",         "price": 200.00,  "duration_hours": 1.0},
    {"name": "RAM Upgrade",             "description": "Install additional or replacement RAM",           "price": 150.00,  "duration_hours": 0.5},
    {"name": "SSD/HDD Installation",    "description": "Install and configure new storage device",       "price": 200.00,  "duration_hours": 1.0},
    {"name": "Thermal Repasting",       "description": "Remove old thermal paste and apply new",         "price": 300.00,  "duration_hours": 1.0},
    {"name": "Data Recovery",           "description": "Recover data from damaged drive",                "price": 1500.00, "duration_hours": 8.0},
    {"name": "Laptop Screen Repair",    "description": "Replace cracked or faulty laptop display",       "price": 2500.00, "duration_hours": 3.0},
    {"name": "PC Assembly",             "description": "Full PC build from parts including cable manage", "price": 800.00,  "duration_hours": 4.0},
    {"name": "Network Setup",           "description": "Router configuration and network troubleshoot",  "price": 400.00,  "duration_hours": 1.5},
    {"name": "Software Installation",   "description": "Install and configure productivity software",    "price": 199.00,  "duration_hours": 0.5},
]

for s in services_data:
    exists = session.query(Service).filter_by(name=s["name"]).first()
    if not exists:
        session.add(Service(**s))
        print(f"  + Service: {s['name']}")
    else:
        print(f"  ~ Skipped (exists): {s['name']}")

session.commit()

# ─────────────────────────────────────────────────────────────
# 5. SERVICE JOBS
# ─────────────────────────────────────────────────────────────
print("\nInserting service jobs...")

customers = session.query(Customer).all()
admin_user = session.query(User).filter_by(username="admin").first()

jobs_data = [
    {
        "customer_id": customers[0].id if customers else None,
        "technician": "Carlo Mendoza",
        "device_description": "Acer Aspire 5 Laptop",
        "issue": "Will not turn on, no power LED",
        "diagnosis": "Faulty DC jack, needs replacement",
        "status": "In Progress", "cost": 850.0,
        "date_in": datetime.now() - timedelta(days=2),
    },
    {
        "customer_id": customers[1].id if len(customers) > 1 else None,
        "technician": "Jose Reyes",
        "device_description": "Custom Desktop PC",
        "issue": "Blue screen of death (BSOD) randomly",
        "diagnosis": "Faulty RAM stick — one 8GB stick failed memtest",
        "status": "Completed", "cost": 200.0,
        "date_in": datetime.now() - timedelta(days=5),
        "date_out": datetime.now() - timedelta(days=3),
    },
    {
        "customer_id": customers[2].id if len(customers) > 2 else None,
        "technician": "Carlo Mendoza",
        "device_description": "HP Pavilion Desktop",
        "issue": "Extremely slow, takes 10 mins to boot",
        "diagnosis": "HDD failing, recommend SSD upgrade",
        "status": "Pending", "cost": 0.0,
        "date_in": datetime.now() - timedelta(hours=3),
    },
    {
        "customer_id": customers[3].id if len(customers) > 3 else None,
        "technician": "Jose Reyes",
        "device_description": "Lenovo IdeaPad Gaming 3",
        "issue": "Overheating and throttling during gaming",
        "diagnosis": "Thermal paste dried out, fan dust clogged",
        "status": "Released", "cost": 550.0,
        "date_in": datetime.now() - timedelta(days=7),
        "date_out": datetime.now() - timedelta(days=6),
    },
    {
        "customer_id": customers[4].id if len(customers) > 4 else None,
        "technician": "Carlo Mendoza",
        "device_description": "Custom Build PC",
        "issue": "No display output after moving to new case",
        "diagnosis": "GPU not fully seated, also front panel connectors loose",
        "status": "Completed", "cost": 200.0,
        "date_in": datetime.now() - timedelta(days=1),
        "date_out": datetime.now(),
    },
    {
        "customer_id": customers[5].id if len(customers) > 5 else None,
        "technician": "Jose Reyes",
        "device_description": "MSI Gaming Laptop GF63",
        "issue": "Cracked screen after drop",
        "diagnosis": "LCD panel replacement required",
        "status": "In Progress", "cost": 3200.0,
        "date_in": datetime.now() - timedelta(days=1),
    },
    {
        "customer_id": None,
        "technician": "Carlo Mendoza",
        "device_description": "Walk-in: Asus ROG Desktop",
        "issue": "Infected with virus, browser redirecting",
        "diagnosis": "Adware and PUP infection",
        "status": "Pending", "cost": 0.0,
        "date_in": datetime.now(),
    },
]

for j in jobs_data:
    job = ServiceJob(
        customer_id=j.get("customer_id"),
        technician=j.get("technician"),
        device_description=j.get("device_description"),
        issue=j.get("issue"),
        diagnosis=j.get("diagnosis"),
        status=j.get("status", "Pending"),
        cost=j.get("cost", 0.0),
        date_in=j.get("date_in", datetime.now()),
        date_out=j.get("date_out"),
    )
    session.add(job)
    print(f"  + Job: {j['device_description']} [{j['status']}]")

session.commit()

# ─────────────────────────────────────────────────────────────
# 6. TRANSACTIONS (Sample Sales)
# ─────────────────────────────────────────────────────────────
print("\nInserting sample transactions...")

products = session.query(Product).all()
prod_map = {p.name: p for p in products}


def make_txn(customer_id, cashier_id, items, discount, payment, days_ago=0):
    subtotal = sum(i["qty"] * i["price"] for i in items)
    total = subtotal - discount
    txn = Transaction(
        customer_id=customer_id,
        cashier_id=cashier_id,
        date=datetime.now() - timedelta(days=days_ago),
        subtotal=subtotal,
        discount=discount,
        total_amount=total,
        amount_paid=total,
        change=0.0,
        payment_method=payment,
        status="Completed"
    )
    session.add(txn)
    session.flush()
    for i in items:
        p = prod_map.get(i["name"])
        if p:
            ti = TransactionItem(
                transaction_id=txn.id,
                product_id=p.id,
                product_name=p.name,
                quantity=i["qty"],
                unit_price=i["price"],
                subtotal=i["qty"] * i["price"]
            )
            session.add(ti)
            p.stock_quantity = max(0, p.stock_quantity - i["qty"])
    return txn


cashier = session.query(User).filter_by(username="cashier1").first()
cashier2 = session.query(User).filter_by(username="cashier2").first()
cust_list = session.query(Customer).all()

txn_data = [
    # Today
    (cust_list[0].id, cashier.id,
     [{"name": "Kingston 8GB DDR4 3200MHz",  "qty": 2, "price": 1299.00},
      {"name": "Thermal Paste (Thermal Grizzly)", "qty": 1, "price": 350.00}],
     0, "Cash", 0),
    (cust_list[1].id, cashier2.id,
     [{"name": "Samsung 870 EVO 500GB SSD",  "qty": 1, "price": 2499.00},
      {"name": "SATA Data Cable",             "qty": 2, "price": 79.00}],
     50, "GCash", 0),
    (None, cashier.id,
     [{"name": "Logitech G102 Gaming Mouse",  "qty": 1, "price": 850.00},
      {"name": "HDMI Cable 2m",               "qty": 1, "price": 199.00}],
     0, "Cash", 0),
    # Yesterday
    (cust_list[2].id, cashier.id,
     [{"name": "AMD Ryzen 5 5600X",           "qty": 1, "price": 9200.00},
      {"name": "MSI B550M PRO-VDH",           "qty": 1, "price": 4500.00},
      {"name": "Kingston 16GB DDR4 3200MHz",  "qty": 2, "price": 2299.00}],
     500, "Card", 1),
    (cust_list[3].id, cashier2.id,
     [{"name": "Corsair CV550 550W",          "qty": 1, "price": 2800.00},
      {"name": "Tecware Nexus M ATX Case",    "qty": 1, "price": 1500.00}],
     0, "GCash", 1),
    # 3 days ago
    (cust_list[4].id, cashier.id,
     [{"name": "NVIDIA RTX 3060 12GB",        "qty": 1, "price": 14500.00}],
     0, "Cash", 3),
    (None, cashier2.id,
     [{"name": "Redragon K552 Mechanical Keyboard", "qty": 1, "price": 1299.00},
      {"name": "Logitech G102 Gaming Mouse",        "qty": 1, "price": 850.00}],
     0, "Cash", 3),
    # 7 days ago
    (cust_list[5].id, cashier.id,
     [{"name": "Intel Core i5-12400F",        "qty": 1, "price": 7500.00},
      {"name": "ASUS B660M-A D4",             "qty": 1, "price": 5800.00},
      {"name": "Kingston 16GB DDR4 3200MHz",  "qty": 1, "price": 2299.00},
      {"name": "Samsung 870 EVO 500GB SSD",   "qty": 1, "price": 2499.00},
      {"name": "Corsair CV550 550W",          "qty": 1, "price": 2800.00},
      {"name": "Tecware Nexus M ATX Case",    "qty": 1, "price": 1500.00}],
     1000, "Bank Transfer", 7),
]

for args in txn_data:
    t = make_txn(*args)
    print(f"  + Transaction #{t.id}: ₱{t.total_amount:,.2f} ({t.payment_method})")

session.commit()
session.close()

# ─────────────────────────────────────────────────────────────
print("\n" + "="*50)
print("  ✅ SAMPLE DATA INSERTED SUCCESSFULLY")
print("="*50)
print("\nAccounts:")
print("  Admin   → username: admin     | password: admin123")
print("  Cashier → username: cashier1  | password: cashier123")
print("  Cashier → username: cashier2  | password: cashier123")
print("  Tech    → username: tech1     | password: tech123")
print("\nRun the app: python main.py")
