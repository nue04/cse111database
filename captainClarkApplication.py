"""
CSE 111 Fall 2026 - Project Checkpoint 3: Draft System
Project Title: Captain Clark's Furniture and Appliance Store DBMS
Team Members: Nue Lopez, Garret Clark

Description:
    Interactive command-line application for Captain Clark's Furniture
    and Appliance Store Store Employees and Warehouse Managers. Connects to 
    Checkpoint2-dbase.sqlite3, enforces foreign key constraints, and executes 
    parameterized SQLite queries and transactions across all 10 store relations.
"""

import sqlite3
from sqlite3 import Error

#   Database file name in sqlite3. To run in terminal, right-click folder and 
#   "Open in Integrated Terminal."
DB_FILE = "Checkpoint2-dbase.sqlite3"

def openConnection(_dbFile):
    print("++++++++++++++++++++++++++++++++++")
    print("Open database: ", _dbFile)

    conn = None

    try:
        conn = sqlite3.connect(_dbFile)
        conn.execute("PRAGMA foreign_keys = ON;")
        print("success")
    except Error as e:
        print(e)

    print("++++++++++++++++++++++++++++++++++")

    return conn

def closeConnection(_conn, _dbFile):
    print("++++++++++++++++++++++++++++++++++")
    print("Close database: ", _dbFile)

    try:
        if _conn is not None:
            _conn.close()
            print("success")
    except Error as e:
        print(e)

    print("++++++++++++++++++++++++++++++++++") 

def create_LowStockView(_conn):
    """Creates a view aggregating total stock across all store locations per product."""
    try:
        _conn.execute("DROP VIEW IF EXISTS LowStockSummary;")
        sql = """
            CREATE VIEW LowStockSummary(productID, productName, productType, productPrice, totalOnHand) AS
            SELECT p.productID, p.productName, p.productType, p.productPrice,
                   COALESCE(SUM(i.quantityOnHand), 0) AS totalOnHand
            FROM products p
            LEFT JOIN inventoryStock i ON p.productID = i.productID
            GROUP BY p.productID, p.productName, p.productType, p.productPrice;
        """
        _conn.execute(sql)
        _conn.commit()
    except Error as e:
        print("View creation error:", e)


# ---------------------------------------------------------
# MENU OPTION 1: Parameterized Product Search (SELECT)
# ---------------------------------------------------------
def option1_search_products(_conn):
    print("\n--- Option 1: Search Products by Type & Price ---")
    p_type = input("Enter Product Type (Furniture / Appliance, or leave blank for all): ").strip()
    try:
        min_price = float(input("Enter Minimum Price ($): ").strip())
        max_price = float(input("Enter Maximum Price ($): ").strip())
    except ValueError:
        print("Invalid price input. Please enter numeric values.")
        return

    try:
        cur = _conn.cursor()
        if p_type:
            sql = """
                SELECT productID, productName, productType, productPrice, productDescription
                FROM products
                WHERE LOWER(productType) = LOWER(?)
                  AND productPrice BETWEEN ? AND ?
                ORDER BY productPrice ASC;
            """
            cur.execute(sql, (p_type, min_price, max_price))
        else:
            sql = """
                SELECT productID, productName, productType, productPrice, productDescription
                FROM products
                WHERE productPrice BETWEEN ? AND ?
                ORDER BY productPrice ASC;
            """
            cur.execute(sql, (min_price, max_price))

        rows = cur.fetchall()
        print(f"\n{'ID':<6} | {'Product Name':<28} | {'Type':<12} | {'Price':>10} | Description")
        print("-" * 85)
        if not rows:
            print("No matching products found.")
        for r in rows:
            print(f"{r[0]:<6} | {r[1]:<28} | {r[2]:<12} | ${r[3]:>9.2f} | {r[4]}")
    except Error as e:
        print("Database error:", e)


# ---------------------------------------------------------
# MENU OPTION 2: Multi-Table Join (Location Inventory)
# ---------------------------------------------------------
def option2_location_inventory(_conn):
    print("\n--- Option 2: View Inventory by Store Section or Aisle ---")
    section_query = input("Enter Section Name keyword (e.g., Living, Kitchen, Backstock): ").strip()

    try:
        cur = _conn.cursor()
        sql = """
            SELECT l.locationID, l.aisleNumber, l.sectionName, l.shelfNumber,
                   p.productID, p.productName, p.productPrice, i.quantityOnHand
            FROM locationsInStore l
            JOIN inventoryStock i ON l.locationID = i.locationID
            JOIN products p ON i.productID = p.productID
            WHERE LOWER(l.sectionName) LIKE LOWER(?)
            ORDER BY l.aisleNumber ASC, l.shelfNumber ASC, p.productName ASC;
        """
        cur.execute(sql, (f"%{section_query}%",))
        rows = cur.fetchall()

        print(f"\n{'LocID':<6} | {'Aisle':<6} | {'Section':<18} | {'Shelf':<6} | {'Product Name':<26} | {'Qty':>5}")
        print("-" * 82)
        if not rows:
            print("No inventory records found for that section.")
        for r in rows:
            print(f"{r[0]:<6} | {r[1]:<6} | {r[2]:<18} | {r[3]:<6} | {r[5]:<26} | {r[7]:>5}")
    except Error as e:
        print("Database error:", e)


# ---------------------------------------------------------
# MENU OPTION 3: View + Aggregate Query (Low-Stock Report)
# ---------------------------------------------------------
def option3_low_stock_report(_conn):
    print("\n--- Option 3: Low-Stock & Supplier Reorder Report ---")
    try:
        threshold = int(input("Show products with total stock at or below: ").strip())
    except ValueError:
        print("Invalid threshold. Please enter an integer.")
        return

    try:
        cur = _conn.cursor()
        sql = """
            SELECT l.productID, l.productName, l.productType, l.totalOnHand,
                   v.vendorName, v.vendorPhone, MIN(s.wholesaleCost) AS bestWholesaleCost
            FROM LowStockSummary l
            LEFT JOIN supply s ON l.productID = s.productID
            LEFT JOIN vendors v ON s.vendorID = v.vendorID
            WHERE l.totalOnHand <= ?
            GROUP BY l.productID, l.productName, l.productType, l.totalOnHand
            ORDER BY l.totalOnHand ASC, l.productName ASC;
        """
        cur.execute(sql, (threshold,))
        rows = cur.fetchall()

        print(f"\n{'ID':<6} | {'Product Name':<26} | {'OnHand':>6} | {'Best Vendor':<24} | {'Wholesale':>10}")
        print("-" * 85)
        if not rows:
            print("All products are above that stock threshold.")
        for r in rows:
            vendor = r[4] if r[4] else "N/A"
            cost = f"${r[6]:.2f}" if r[6] is not None else "N/A"
            print(f"{r[0]:<6} | {r[1]:<26} | {r[3]:>6} | {vendor:<24} | {cost:>10}")
    except Error as e:
        print("Database error:", e)


# ---------------------------------------------------------
# MENU OPTION 4: Parameterized INSERT (Customer & Order)
# ---------------------------------------------------------
def option4_create_customer_order(_conn):
    print("\n--- Option 4: Create New Customer Order ---")
    is_new = input("Is this a new customer? (y/n): ").strip().lower()

    try:
        cur = _conn.cursor()
        if is_new == 'y':
            cust_name = input("Customer Full Name: ").strip()
            if not cust_name:
                print("[ERROR] Customer name cannot be blank.")
                _conn.rollback()
                return
            cust_email = input("Customer Email: ").strip()
            cust_addr = input("Customer Address: ").strip()
            cur.execute(
                """
                INSERT INTO customers (custName, custEmail, custAddr, custBalance)
                VALUES (?, ?, ?, 0.00);
                """,
                (cust_name, cust_email, cust_addr)
            )
            cust_id = cur.lastrowid
            print(f"Registered new customer with ID: {cust_id}")
        elif is_new == 'n':
            cust_id = int(input("Existing Customer ID: ").strip())
        else:
            print("[ERROR] Please enter 'y' or 'n'.")
            _conn.rollback()
            return

        emp_id = int(input("Assisting Employee ID: ").strip())
        priority = int(input("Order Priority (1=High, 2=Medium, 3=Low): ").strip())
        ship_addr = input("Shipping Address: ").strip()
        order_desc = input("Order Description / Notes: ").strip()
        total_price = 0.00

        if priority not in (1, 2, 3):
            print("Priority must be 1, 2, or 3.")
            _conn.rollback()
            return

        cur.execute(
            """
            INSERT INTO orders (orderPriority, shipAddr, totalPrice, orderDate, orderDescription, custID, employeeID)
            VALUES (?, ?, ?, DATE('now', 'localtime'), ?, ?, ?);
            """,
            (priority, ship_addr, total_price, order_desc, cust_id, emp_id)
        )
        new_order_id = cur.lastrowid
        _conn.commit()
        print(f"Success! Created Order #{new_order_id} for Customer #{cust_id} (assisted by Employee #{emp_id}).")

    except ValueError:
        _conn.rollback()
        print("Invalid numeric ID or priority entered. Transaction cancelled.")
    except Error as e:
        _conn.rollback()
        print("Database error (check that Customer ID and Employee ID exist):", e)


# ---------------------------------------------------------
# MENU OPTION 5: Transactional INSERT + UPDATE (Order Item & Stock)
# ---------------------------------------------------------
def option5_add_order_item(_conn):
    """Add a product line item to an order, deduct stock, and update totals."""
    print("\n--- Option 5: Add Order Item & Deduct Stock ---")

    try:
        order_id = int(input("Enter Order ID (from Option 4 or existing): ").strip())
        product_id = int(input("Enter Product ID to add: ").strip())
        location_id = int(input("Enter Store Location ID to fulfill from: ").strip())
        qty = int(input("Enter Quantity: ").strip())

        if qty <= 0:
            print("[ERROR] Quantity must be greater than 0.")
            return

        cur = _conn.cursor()

        # 1. Verify order exists and retrieve its customer ID
        cur.execute("SELECT custID FROM orders WHERE orderID = ?;", (order_id,))
        order_row = cur.fetchone()
        if not order_row:
            print(f"[ERROR] Order ID {order_id} does not exist.")
            return
        cust_id = order_row[0]

        # 2. Verify product exists and retrieve retail price
        cur.execute(
            "SELECT productName, productPrice FROM products WHERE productID = ?;",
            (product_id,),
        )
        prod_row = cur.fetchone()
        if not prod_row:
            print(f"[ERROR] Product ID {product_id} does not exist.")
            return
        prod_name, unit_price = prod_row[0], float(prod_row[1])
        line_total = round(unit_price * qty, 2)

# Incomplete. Going to finish later. 

    except Error as e:
        _conn.rollback()
        print("Database error while adding order item:", e)


# ---------------------------------------------------------
# MENU OPTION 6: Parameterized UPDATE (Restock Store Location)
# ---------------------------------------------------------
def option6_restock_location(_conn):
    """Increase quantityOnHand for a product at a specific store location."""
    print("\n--- Option 6: Restock Store Location ---")

    try:
        product_id = int(input("Enter Product ID to restock: ").strip())
        location_id = int(input("Enter Store Location ID: ").strip())
        add_qty = int(input("Enter Quantity to add: ").strip())

        if add_qty <= 0:
            print("[ERROR] Restock quantity must be greater than 0.")
            return

        cur = _conn.cursor()

# Incomplete. Going to finish later. 

    except Error as e:
        _conn.rollback()
        print("Database error while restocking inventory:", e)


# ---------------------------------------------------------
# MENU OPTION 7: Process Return & Restore Stock (TRANSACTIONAL DELETE CASCADE)
# ---------------------------------------------------------
def option7_process_return(_conn):
    """Process a full order return: restore stock, adjust balance, and delete order."""
    print("\n--- Option 7: Process Return & Restore Stock ---")

    try:
        order_id = int(input("Enter Order ID to return/cancel: ").strip())
        location_id = int(input("Enter Store Location ID to return items into: ").strip())

        cur = _conn.cursor()

        # 1. Verify order exists and get customer & totalPrice
# Incomplete. Going to finish later. 

    except Error as e:
        _conn.rollback()
        print("Database error while processing return:", e)

# Incomplete. Going to complete later. 
def menuOption8(_conn):
    print("Testing Menu Option 8")


def displayMenu(_conn):
    print("\n==================================")
    print("Captain Clark's Store DBMS - Menu")
    print("==================================")
    print("0. Exit")
    print("1. Search Products by Type & Price Range")
    print("2. View Store Inventory by Section")
    print("3. Low-Stock & Supplier Reorder Report")
    print("4. Register Customer & Create New Order")


def main():
    # create a database connection
    conn = openConnection(DB_FILE)

    if conn is None:
        return

    actions = {
    "1": option1_search_products,
    "2": option2_location_inventory,
    "3": option3_low_stock_report,
    "4": option4_create_customer_order,
    "5": option5_add_order_item,
    "6": option6_restock_location,
    "7": option7_process_return,
    "8": menuOption8,
    }
    
    try:
        while True:
            displayMenu(DB_FILE)
            choice = input("Select an option (0-8): ").strip()
            if choice == "0":
                print("Closing database connection. Goodbye!")
                break
            action = actions.get(choice)
            if action:
                action(conn)
            else:
                print("[ERROR] Invalid selection. Please choose a number from 0 to 8.\n\n\n")
    finally:
        conn.close()
    closeConnection(conn, DB_FILE)

if __name__ == "__main__":
    main()
