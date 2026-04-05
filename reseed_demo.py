"""
TechServe POS — Demo Data Reseeder
Clears all existing transactions & service jobs, resets stock quantities,
then inserts realistic demo data spread over the past 30 days.

Run: python reseed_demo.py
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database.db import get_session
from models.product import Product
from models.customer import Customer
from models.service import ServiceJob
from models.transaction import Transaction, TransactionItem
from models.user import User
from datetime import datetime, timedelta

session = get_session()
BASE = datetime.now().replace(microsecond=0)

print("=== TechServe Demo Data Reseeder ===\n")

# ─────────────────────────────────────────────────────────────────────────────
# Step 1 — Clear existing transactions & service jobs
# ─────────────────────────────────────────────────────────────────────────────
print("Clearing existing transaction items...")
session.query(TransactionItem).delete()
session.commit()

print("Clearing existing transactions...")
session.query(Transaction).delete()
session.commit()

print("Clearing existing service jobs...")
session.query(ServiceJob).delete()
session.commit()
print("  ✓ Done\n")

# ─────────────────────────────────────────────────────────────────────────────
# Step 2 — Reset stock quantities to original seed values
# ─────────────────────────────────────────────────────────────────────────────
print("Resetting stock quantities...")

ORIG_STOCK = {
    "CPU-I5-12400F":   8,
    "CPU-I7-12700K":   4,
    "CPU-R5-5600X":    6,
    "CPU-R7-5800X":    3,
    "MB-ASUS-B660MA":  5,
    "MB-MSI-B550M":    4,
    "MB-GB-B760M":     3,
    "RAM-KG-8GB-DD4":  2,
    "RAM-KG-16GB-DD4": 10,
    "RAM-CR-32GB-DD4": 4,
    "RAM-TF-16GB-DD5": 3,
    "GPU-NV-RTX4060":  3,
    "GPU-NV-RTX3060":  2,
    "GPU-AMD-RX6600":  4,
    "SSD-SAM-870-500": 12,
    "SSD-SAM-870-1TB": 7,
    "HDD-WD-BLUE-1TB": 9,
    "NVME-KG-NV2-500": 1,
    "PSU-CR-CV550":    5,
    "PSU-SS-GX650":    3,
    "COOL-DP-AK400":   6,
    "COOL-NZXT-240":   2,
    "CASE-TW-NEXUSM":  4,
    "CASE-LL-LC216":   2,
    "PERI-LG-G102":    15,
    "PERI-RD-K552":    8,
    "MON-AOC-24G2":    3,
    "ACC-SATA-CABLE":  30,
    "ACC-TG-PASTE":    20,
    "ACC-HDMI-2M":     25,
}

products  = session.query(Product).all()
prod_map  = {p.barcode: p for p in products}

for barcode, qty in ORIG_STOCK.items():
    p = prod_map.get(barcode)
    if p:
        p.stock_quantity = qty

session.commit()
print("  ✓ Done\n")

# ─────────────────────────────────────────────────────────────────────────────
# Step 3 — Helpers
# ─────────────────────────────────────────────────────────────────────────────
cashier1 = session.query(User).filter_by(username="cashier1").first()
cashier2 = session.query(User).filter_by(username="cashier2").first()
admin    = session.query(User).filter_by(username="admin").first()
custs    = session.query(Customer).all()
c = [cu.id for cu in custs]   # numeric IDs by index


def ts(days_ago_n, hour=10, minute=0):
    """Return a datetime N days ago at the given hour:minute."""
    d = BASE - timedelta(days=days_ago_n)
    return d.replace(hour=hour, minute=minute, second=0)


def add_txn(customer_id, cashier_id, item_list, discount, payment, dt):
    """item_list: list of (barcode, qty, unit_price)"""
    subtotal = sum(qty * price for _, qty, price in item_list)
    total    = max(subtotal - discount, 0)
    tendered = total + (50 if payment == "Cash" else 0)
    txn = Transaction(
        customer_id=customer_id,
        cashier_id=cashier_id,
        date=dt,
        subtotal=subtotal,
        discount=discount,
        total_amount=total,
        amount_paid=tendered,
        change=tendered - total,
        payment_method=payment,
        status="Completed",
    )
    session.add(txn)
    session.flush()
    for barcode, qty, price in item_list:
        p = prod_map.get(barcode)
        if p:
            session.add(TransactionItem(
                transaction_id=txn.id,
                product_id=p.id,
                product_name=p.name,
                quantity=qty,
                unit_price=price,
                subtotal=qty * price,
            ))
            p.stock_quantity = max(0, p.stock_quantity - qty)
    return txn


# ─────────────────────────────────────────────────────────────────────────────
# Step 4 — Insert ~40 transactions spread over 30 days
# ─────────────────────────────────────────────────────────────────────────────
print("Inserting transactions...")

# (customer_id, cashier_id, [(barcode, qty, price)], discount, payment, datetime)
txns = [
    # ── Day 30 ──────────────────────────────────────────────────────────────
    (c[7] if len(c)>7 else None, cashier2.id,
     [("PERI-LG-G102",1,850), ("PERI-RD-K552",1,1299), ("ACC-HDMI-2M",1,199)],
     0, "Cash", ts(30, 11, 15)),

    # ── Day 28 ──────────────────────────────────────────────────────────────
    (c[0], cashier1.id,
     [("RAM-KG-16GB-DD4",2,2299), ("ACC-SATA-CABLE",2,79)],
     0, "GCash", ts(28, 10, 30)),
    (None, cashier2.id,
     [("ACC-TG-PASTE",1,350), ("ACC-SATA-CABLE",1,79)],
     0, "Cash", ts(28, 14, 45)),

    # ── Day 26 ──────────────────────────────────────────────────────────────
    (c[1], cashier1.id,
     [("SSD-SAM-870-500",1,2499), ("HDD-WD-BLUE-1TB",1,1999)],
     100, "Card", ts(26, 9, 20)),

    # ── Day 25 ──────────────────────────────────────────────────────────────
    (c[2], cashier2.id,
     [("CPU-R5-5600X",1,9200), ("MB-MSI-B550M",1,4500),
      ("RAM-KG-16GB-DD4",1,2299), ("COOL-DP-AK400",1,1800)],
     500, "Bank Transfer", ts(25, 11, 0)),

    # ── Day 24 ──────────────────────────────────────────────────────────────
    (None, cashier1.id,
     [("ACC-HDMI-2M",1,199), ("PERI-LG-G102",1,850)],
     0, "Cash", ts(24, 15, 30)),

    # ── Day 22 ──────────────────────────────────────────────────────────────
    (c[3], cashier2.id,
     [("GPU-AMD-RX6600",1,12000), ("PSU-CR-CV550",1,2800)],
     0, "GCash", ts(22, 10, 45)),
    (None, cashier1.id,
     [("ACC-TG-PASTE",2,350), ("ACC-SATA-CABLE",3,79)],
     0, "Cash", ts(22, 16, 0)),

    # ── Day 21 ──────────────────────────────────────────────────────────────
    (c[4], cashier1.id,
     [("SSD-SAM-870-1TB",1,4299)],
     0, "GCash", ts(21, 9, 0)),

    # ── Day 20 ──────────────────────────────────────────────────────────────
    (c[5], cashier2.id,
     [("CPU-I5-12400F",1,7500), ("MB-ASUS-B660MA",1,5800),
      ("RAM-KG-16GB-DD4",1,2299), ("SSD-SAM-870-500",1,2499),
      ("PSU-CR-CV550",1,2800), ("CASE-TW-NEXUSM",1,1500)],
     1000, "Bank Transfer", ts(20, 13, 30)),

    # ── Day 18 ──────────────────────────────────────────────────────────────
    (c[6], cashier1.id,
     [("PERI-RD-K552",1,1299), ("ACC-HDMI-2M",1,199)],
     0, "Cash", ts(18, 11, 0)),

    # ── Day 17 ──────────────────────────────────────────────────────────────
    (c[0], cashier2.id,
     [("RAM-CR-32GB-DD4",1,4800)],
     0, "GCash", ts(17, 14, 15)),
    (None, cashier1.id,
     [("ACC-SATA-CABLE",4,79), ("ACC-TG-PASTE",1,350)],
     0, "Cash", ts(17, 16, 45)),

    # ── Day 15 ──────────────────────────────────────────────────────────────
    (c[1], cashier2.id,
     [("MON-AOC-24G2",1,8500)],
     0, "Card", ts(15, 10, 0)),
    (c[7] if len(c)>7 else None, cashier1.id,
     [("CPU-R7-5800X",1,13800), ("MB-GB-B760M",1,5200),
      ("RAM-TF-16GB-DD5",1,3500), ("GPU-NV-RTX4060",1,18500),
      ("PSU-SS-GX650",1,5500), ("CASE-LL-LC216",1,4200)],
     2000, "Bank Transfer", ts(15, 15, 0)),

    # ── Day 13 ──────────────────────────────────────────────────────────────
    (c[2], cashier1.id,
     [("SSD-SAM-870-500",1,2499), ("HDD-WD-BLUE-1TB",1,1999),
      ("ACC-SATA-CABLE",2,79)],
     0, "GCash", ts(13, 9, 45)),

    # ── Day 12 ──────────────────────────────────────────────────────────────
    (None, cashier2.id,
     [("PERI-LG-G102",2,850), ("ACC-HDMI-2M",1,199)],
     0, "Cash", ts(12, 13, 30)),

    # ── Day 10 ──────────────────────────────────────────────────────────────
    (c[3], cashier1.id,
     [("COOL-DP-AK400",1,1800), ("ACC-TG-PASTE",1,350)],
     0, "Cash", ts(10, 10, 15)),
    (c[4], cashier2.id,
     [("CPU-I7-12700K",1,14500), ("GPU-NV-RTX3060",1,14500),
      ("RAM-CR-32GB-DD4",1,4800)],
     500, "Card", ts(10, 14, 0)),

    # ── Day 8 ───────────────────────────────────────────────────────────────
    (c[5], cashier1.id,
     [("SSD-SAM-870-500",2,2499)],
     0, "GCash", ts(8, 11, 30)),

    # ── Day 7 ───────────────────────────────────────────────────────────────
    (None, cashier2.id,
     [("PERI-RD-K552",1,1299), ("PERI-LG-G102",1,850), ("ACC-HDMI-2M",1,199)],
     0, "Cash", ts(7, 10, 0)),
    (c[6], cashier1.id,
     [("CPU-I5-12400F",1,7500), ("RAM-KG-16GB-DD4",2,2299),
      ("COOL-DP-AK400",1,1800)],
     300, "GCash", ts(7, 15, 45)),

    # ── Day 6 ───────────────────────────────────────────────────────────────
    (c[0], cashier2.id,
     [("HDD-WD-BLUE-1TB",1,1999), ("ACC-SATA-CABLE",2,79)],
     0, "Cash", ts(6, 9, 0)),

    # ── Day 5 ───────────────────────────────────────────────────────────────
    (c[1], cashier1.id,
     [("GPU-AMD-RX6600",1,12000)],
     0, "Card", ts(5, 14, 20)),
    (None, cashier2.id,
     [("ACC-TG-PASTE",2,350), ("ACC-HDMI-2M",2,199)],
     0, "Cash", ts(5, 16, 0)),

    # ── Day 3 ───────────────────────────────────────────────────────────────
    (c[2], cashier1.id,
     [("CPU-R5-5600X",1,9200), ("MB-MSI-B550M",1,4500)],
     200, "Bank Transfer", ts(3, 10, 30)),
    (c[7] if len(c)>7 else None, cashier2.id,
     [("RAM-KG-16GB-DD4",2,2299), ("SSD-SAM-870-1TB",1,4299)],
     0, "GCash", ts(3, 13, 0)),

    # ── Day 2 ───────────────────────────────────────────────────────────────
    (c[3], cashier1.id,
     [("PERI-LG-G102",1,850), ("PERI-RD-K552",1,1299)],
     0, "Cash", ts(2, 11, 0)),

    # ── Day 1 (yesterday) ───────────────────────────────────────────────────
    (c[4], cashier2.id,
     [("CPU-I5-12400F",1,7500), ("MB-ASUS-B660MA",1,5800),
      ("RAM-KG-16GB-DD4",1,2299), ("SSD-SAM-870-500",1,2499),
      ("CASE-TW-NEXUSM",1,1500), ("COOL-DP-AK400",1,1800)],
     500, "Bank Transfer", ts(1, 10, 0)),
    (None, cashier1.id,
     [("ACC-SATA-CABLE",5,79), ("ACC-TG-PASTE",2,350), ("ACC-HDMI-2M",2,199)],
     0, "Cash", ts(1, 14, 30)),

    # ── Today ────────────────────────────────────────────────────────────────
    (c[5], cashier1.id,
     [("SSD-SAM-870-500",1,2499), ("HDD-WD-BLUE-1TB",1,1999)],
     100, "GCash", ts(0, 9, 45)),
    (c[0], cashier2.id,
     [("RAM-KG-16GB-DD4",1,2299), ("ACC-TG-PASTE",1,350),
      ("ACC-SATA-CABLE",2,79)],
     0, "Cash", ts(0, 11, 20)),
    (None, cashier1.id,
     [("PERI-LG-G102",1,850), ("MON-AOC-24G2",1,8500)],
     0, "Card", ts(0, 14, 0)),
]

for cust_id, cash_id, items, disc, pay, dt in txns:
    t = add_txn(cust_id, cash_id, items, disc, pay, dt)
    print(f"  + {dt.strftime('%m/%d')}  {pay:<14} ₱{t.total_amount:>10,.2f}")

session.commit()
print(f"\n  ✓ {len(txns)} transactions inserted\n")

# ─────────────────────────────────────────────────────────────────────────────
# Step 5 — Insert 15 service jobs spread over 30 days
# ─────────────────────────────────────────────────────────────────────────────
print("Inserting service jobs...")

jobs = [
    # Released jobs (older, completed and picked up)
    dict(customer_id=c[0], technician="Carlo Mendoza",
         device_description="Dell Inspiron 15 Laptop",
         issue="Screen flickering and display lines",
         diagnosis="LCD ribbon cable loose, slight GPU driver issue",
         status="Released", cost=1200.0,
         date_in=ts(29,9,0), date_out=ts(27,15,0),
         parts_used="LCD ribbon cable",
         notes="Monitor output tested fine after repair"),

    dict(customer_id=c[1], technician="Jose Reyes",
         device_description="Custom Gaming PC",
         issue="No POST, no display after RAM upgrade",
         diagnosis="Incompatible RAM kit — replaced with correct spec",
         status="Released", cost=200.0,
         date_in=ts(25,10,0), date_out=ts(25,14,0),
         parts_used=None,
         notes="RAM reseated and tested, all ok"),

    dict(customer_id=c[2], technician="Carlo Mendoza",
         device_description="HP Pavilion Desktop",
         issue="Extremely slow performance, frequent freezing",
         diagnosis="HDD near failure, Windows corruption detected",
         status="Released", cost=700.0,
         date_in=ts(22,8,30), date_out=ts(20,16,0),
         parts_used="Samsung 870 EVO 500GB SSD",
         notes="Data migrated to SSD, fresh Windows 11 install"),

    dict(customer_id=c[5], technician="Jose Reyes",
         device_description="MSI GF75 Gaming Laptop",
         issue="Overheating and throttling during games",
         diagnosis="Dried thermal paste, clogged fan vents",
         status="Released", cost=550.0,
         date_in=ts(15,10,0), date_out=ts(14,17,0),
         parts_used="Thermal Grizzly Conductonaut",
         notes="Temps reduced by 18°C after repaste and cleaning"),

    dict(customer_id=c[7] if len(c)>7 else None, technician="Carlo Mendoza",
         device_description="Office Desktops x3 (bulk job)",
         issue="Slow performance, OS upgrade to Windows 11",
         diagnosis="RAM upgrade + SSD install on all 3 units",
         status="Released", cost=2400.0,
         date_in=ts(8,9,0), date_out=ts(7,17,0),
         parts_used="3x Kingston 16GB DDR4, 3x Samsung 870 EVO 500GB SSD",
         notes="Bulk job for TechHub Solutions — all units tested"),

    # Completed jobs (done but not picked up or walk-in)
    dict(customer_id=c[4], technician="Carlo Mendoza",
         device_description="ASUS ROG Desktop",
         issue="Virus/adware, browser hijacked",
         diagnosis="Multiple PUPs, adware extensions, hosts file modified",
         status="Completed", cost=350.0,
         date_in=ts(18,9,0), date_out=ts(18,13,0),
         parts_used=None,
         notes="Full malware removal, browser and startup reset"),

    dict(customer_id=c[6], technician="Jose Reyes",
         device_description="Custom PC Build — new assembly",
         issue="PC assembly service for new build",
         diagnosis="Full build from customer-provided parts",
         status="Completed", cost=800.0,
         date_in=ts(10,8,0), date_out=ts(10,13,0),
         parts_used=None,
         notes="All parts tested, 2hr stress test passed"),

    dict(customer_id=c[1], technician="Carlo Mendoza",
         device_description="Custom Gaming PC v2",
         issue="BSOD PAGE_FAULT_IN_NONPAGED_AREA on boot",
         diagnosis="Failing NVMe SSD",
         status="Completed", cost=200.0,
         date_in=ts(4,10,0), date_out=ts(4,14,30),
         parts_used=None,
         notes="NVMe replaced, Windows reinstalled, stable"),

    # In Progress jobs
    dict(customer_id=None, technician="Carlo Mendoza",
         device_description="Walk-in: Acer Nitro 5",
         issue="Will not charge, power LED off",
         diagnosis="Faulty DC jack, solder joint cracked",
         status="In Progress", cost=850.0,
         date_in=ts(5,14,0), date_out=None,
         parts_used=None,
         notes="Ordered replacement DC jack"),

    dict(customer_id=c[2], technician="Jose Reyes",
         device_description="HP ProBook 450 G8",
         issue="Cracked screen after accidental fall",
         diagnosis="IPS panel cracked, no liquid damage to board",
         status="In Progress", cost=3200.0,
         date_in=ts(3,13,0), date_out=None,
         parts_used=None,
         notes="Replacement panel ordered, ETA 2 days"),

    dict(customer_id=c[4], technician="Jose Reyes",
         device_description="Asus TUF Gaming F15",
         issue="Loud grinding noise from inside laptop",
         diagnosis="Left fan bearing worn out",
         status="In Progress", cost=600.0,
         date_in=ts(1,14,0), date_out=None,
         parts_used=None,
         notes="Replacement fan ordered"),

    # Pending jobs (just came in)
    dict(customer_id=c[3], technician="Jose Reyes",
         device_description="Lenovo ThinkPad E14",
         issue="Battery draining fast, only 1hr runtime",
         diagnosis="Battery cells degraded — health at 41%",
         status="Pending", cost=0.0,
         date_in=ts(2,11,0), date_out=None,
         parts_used=None,
         notes="Waiting for replacement battery part"),

    dict(customer_id=c[3], technician="Carlo Mendoza",
         device_description="Generic Desktop PC",
         issue="PC won't power on at all",
         diagnosis="PSU dead — failed capacitors confirmed",
         status="Pending", cost=0.0,
         date_in=ts(1,10,30), date_out=None,
         parts_used=None,
         notes="Awaiting customer confirmation for PSU replacement"),

    dict(customer_id=c[5], technician="Carlo Mendoza",
         device_description="Office Network — 6 workstations",
         issue="New office network setup and configuration",
         diagnosis="Router + managed switch installation",
         status="Pending", cost=0.0,
         date_in=ts(0,9,0), date_out=None,
         parts_used=None,
         notes="Scheduled for this afternoon"),

    # Cancelled
    dict(customer_id=c[0], technician="Jose Reyes",
         device_description="Toshiba Satellite Laptop (old)",
         issue="Data recovery — HDD clicking sounds",
         diagnosis="HDD platters physically damaged — partial recovery only",
         status="Cancelled", cost=0.0,
         date_in=ts(6,11,0), date_out=None,
         parts_used=None,
         notes="Customer declined after receiving cost estimate"),
]

for j in jobs:
    session.add(ServiceJob(**j))
    status_pad = f"[{j['status']}]".ljust(14)
    print(f"  + {j['date_in'].strftime('%m/%d')}  {status_pad}  {j['device_description'][:40]}")

session.commit()
print(f"\n  ✓ {len(jobs)} service jobs inserted\n")

session.close()

# ─────────────────────────────────────────────────────────────────────────────
print("=" * 55)
print("  ✅  DEMO DATA RESEEDED SUCCESSFULLY")
print("=" * 55)

# Tally
statuses = {}
for j in jobs:
    statuses[j["status"]] = statuses.get(j["status"], 0) + 1

print(f"\n  Transactions : {len(txns):>3}  (spread over 30 days)")
print(f"  Service Jobs : {len(jobs):>3}  ", end="")
print("  |  ".join(f"{s}: {n}" for s, n in sorted(statuses.items())))
print("\n  Run the app:  python main.py")
