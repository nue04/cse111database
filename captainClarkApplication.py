"""
CSE 111 Fall 2026 - Project Checkpoint 3: Draft System
Project Title: Captain Clark's Furniture and Appliance Store DBMS
Team Members: Nue Lopez, Garret Clark

Overview:
    Interactive command-line application for Captain Clark's Furniture
    and Appliance Store Store Employees and Warehouse Managers. Connects to 
    Checkpoint2-dbase.sqlite3, enforces foreign key constraints, executes 
    SQLite queries, involves transactions across all 10 store relations,
    and uses Python to implement the user interface through the terminal.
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
    """Search products by optional type, optional keyword, and price range."""
    print("\n--- Option 1: Search Products by Type, Keyword & Price ---")
    p_type = input(
        "Enter Product Type (Furniture / Appliance, or leave blank for all): "
    ).strip()
    keyword = input(
        "Enter specific item keyword (e.g., chair, desk, mattress, fridge, dryer, air, etc, or leave blank for all): "
    ).strip()

    try:
        min_price = float(input("Enter Minimum Price ($): ").strip())
        max_price = float(input("Enter Maximum Price ($): ").strip())
    except ValueError:
        print("Invalid price input; Enter numeric values.")
        return

    try:
        cur = _conn.cursor()
        kw_pattern = f"%{keyword}%"

        if p_type and keyword:
            sql = """
                SELECT productID, productName, productType, productPrice, productDescription
                FROM products
                WHERE LOWER(productType) = LOWER(?)
                  AND (LOWER(productName) LIKE LOWER(?) OR LOWER(productDescription) LIKE LOWER(?))
                  AND productPrice BETWEEN ? AND ?
                ORDER BY productPrice ASC;
            """
            cur.execute(sql, (p_type, kw_pattern, kw_pattern, min_price, max_price))
        elif p_type:
            sql = """
                SELECT productID, productName, productType, productPrice, productDescription
                FROM products
                WHERE LOWER(productType) = LOWER(?)
                  AND productPrice BETWEEN ? AND ?
                ORDER BY productPrice ASC;
            """
            cur.execute(sql, (p_type, min_price, max_price))
        elif keyword:
            sql = """
                SELECT productID, productName, productType, productPrice, productDescription
                FROM products
                WHERE (LOWER(productName) LIKE LOWER(?) OR LOWER(productDescription) LIKE LOWER(?))
                  AND productPrice BETWEEN ? AND ?
                ORDER BY productPrice ASC;
            """
            cur.execute(sql, (kw_pattern, kw_pattern, min_price, max_price))
        else:
            sql = """
                SELECT productID, productName, productType, productPrice, productDescription
                FROM products
                WHERE productPrice BETWEEN ? AND ?
                ORDER BY productPrice ASC;
            """
            cur.execute(sql, (min_price, max_price))

        rows = cur.fetchall()
        print(
            f"\n{'ID':<6} | {'Product Name':<28} | {'Type':<12} | {'Price':>10} | Description"
        )
        print("-" * 85)
        if not rows:
            print("No matching products found.")
        for r in rows:
            print(
                f"{r[0]:<6} | {r[1]:<28} | {r[2]:<12} | ${r[3]:>9.2f} | {r[4]}"
            )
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
    create_LowStockView(_conn)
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


# MENU OPTION 5: Transactional INSERT + UPDATE (Order Item & Stock)
# -----------------------------------------------------------------
def option5_addOrderItem(_conn):
    # Add a product line item to an order, deduct stock, and update totals.
    print("\n--- Option 5: Add Order Item & Deduct Stock ---")

    try: #  Requesting input from user to locate 
        order_id = int(input("Enter Order ID (from Option 4 or existing): ").strip())
        product_id = int(input("Enter Product ID to add: ").strip())
        location_id = int(input("Enter Store Location ID to fulfill from: ").strip())
        qty = int(input("Enter Quantity: ").strip())

        if qty <= 0:
            print("Error: Quantity must be greater than 0.")
            return

        cur = _conn.cursor()

        # 1. Verifies if order exists and retrieve customerID
        cur.execute("SELECT custID FROM orders WHERE orderID = ?;", (order_id,))
        order_row = cur.fetchone()
        if not order_row:
            print(f"Error: Order ID {order_id} does not exist.")
            return
        cust_id = order_row[0]

        # 2. Verifies if product exists and retrieves retail price
        cur.execute(
            "SELECT productName, productPrice FROM products WHERE productID = ?;",
            (product_id,),
        )
        prod_row = cur.fetchone()
        if not prod_row:
            print(f"Error: Product ID {product_id} does not exist.")
            return
        prod_name, unit_price = prod_row[0], float(prod_row[1])
        line_total = round(unit_price * qty, 2)

        # 3. Verify sufficient stock at the chosen store location
        cur.execute(
            "SELECT quantityOnHand FROM inventoryStock WHERE productID = ? AND locationID = ?;",
            (product_id, location_id),
        )
        stock_row = cur.fetchone()
        if not stock_row or stock_row[0] < qty:
            avail = stock_row[0] if stock_row else 0
            print(
                f"Error: Insufficient stock for '{prod_name}' at Location {location_id} "
                f"(Available: {avail}, Requested: {qty})."
            )
            return

        # 4. Insert or increment line item in orderItems. 
        cur.execute(
            "SELECT quantity FROM orderItems WHERE orderID = ? AND productID = ?;",
            (order_id, product_id),
        )
        existing_item = cur.fetchone()
        if existing_item:
            cur.execute(
                """
                UPDATE orderItems
                SET quantity = quantity + ?
                WHERE orderID = ? AND productID = ?;
                """,
                (qty, order_id, product_id),
            )
        else:
            cur.execute(
                "INSERT INTO orderItems (orderID, productID, quantity) VALUES (?, ?, ?);",
                (order_id, product_id, qty),
            )

        # 5. Deduct inventoryStock at the fulfillment location
        cur.execute(
            """
            UPDATE inventoryStock
            SET quantityOnHand = quantityOnHand - ?
            WHERE productID = ? AND locationID = ?;
            """,
            (qty, product_id, location_id),
        )

        # 6. Update order totalPrice and customer custBalance
        cur.execute(
            "UPDATE orders SET totalPrice = ROUND(totalPrice + ?, 2) WHERE orderID = ?;",
            (line_total, order_id),
        )
        cur.execute(
            "UPDATE customers SET custBalance = ROUND(custBalance + ?, 2) WHERE custID = ?;",
            (line_total, cust_id),
        )

        _conn.commit()
        print(
            f"Success! Added {qty}x '{prod_name}' (${line_total:.2f}) to Order #{order_id}. "
            f"Stock at Location {location_id} reduced by {qty}."
        )

    except ValueError:
        _conn.rollback()
        print("Error: Values must be integers.")
    except Error as e:
        _conn.rollback()
        print("Database error while adding order item:", e)


# MENU OPTION 6: Parameterized UPDATE (Restock Store Location)
# -------------------------------------------------------------
def option6_restockLocation(_conn):
    #   Increase quantityOnHand for a product at a specific store location.
    print("\n--- Option 6: Restock Store Location ---")

    try:
        product_id = int(input("Enter Product ID to restock: ").strip())
        location_id = int(input("Enter Store Location ID: ").strip())
        add_qty = int(input("Enter Quantity to add: ").strip())

        if add_qty <= 0:
            print("Error: Restock quantity must be greater than 0.")
            return

        cur = _conn.cursor()

        # Update existing inventory record for (productID, locationID)
        cur.execute(
            """
            UPDATE inventoryStock
            SET quantityOnHand = quantityOnHand + ?
            WHERE productID = ? AND locationID = ?;
            """,
            (add_qty, product_id, location_id),
        )

        if cur.rowcount == 0:
            _conn.rollback()
            print(
                f"Error: No inventory record found for Product ID {product_id} "
                f"at Location ID {location_id}."
            )
            return

        # Find updated stock count for confirmation
        cur.execute(
            """
            SELECT P.productName, L.sectionName, L.aisleNumber, I.quantityOnHand
            FROM inventoryStock I
            JOIN products P ON I.productID = P.productID
            JOIN locationsInStore L ON I.locationID = L.locationID
            WHERE I.productID = ? AND I.locationID = ?;
            """,
            (product_id, location_id),
        )
        row = cur.fetchone()
        _conn.commit()

        print(
            f"Success! Restocked '{row[0]}' at {row[1]} (Aisle {row[2]}). "
            f"New Quantity On Hand: {row[3]}."
        )

    except ValueError:
        _conn.rollback()
        print("Error: Product ID, Location ID, and Quantity must be integers.")
    except Error as e:
        _conn.rollback()
        print("Database error while restocking inventory:", e)


# MENU OPTION 7: Process Return & Restore Stock (TRANSACTIONAL DELETE CASCADE)
# ------------------------------------------------------------------------------
def option7_processReturn(_conn):
    #   Process a full order return: restore stock, adjust balance, and delete order.
    print("\n--- Option 7: Process Return & Restore Stock ---")

    try:
        order_id = int(input("Enter Order ID to return/cancel: ").strip())
        location_id = int(input("Enter Store Location ID to return items into: ").strip())

        cur = _conn.cursor()

        # Verify order exists to get customer & totalPrice
        cur.execute(
            "SELECT custID, totalPrice, orderDate FROM orders WHERE orderID = ?;",
            (order_id,),
        )
        order_row = cur.fetchone()
        if not order_row:
            print(f"Error: Order ID {order_id} does not exist.")
            return
        cust_id, total_price, order_date = order_row[0], float(order_row[1]), order_row[2]

        #Verifies return location exists
        cur.execute(
            "SELECT sectionName FROM locationsInStore WHERE locationID = ?;",
            (location_id,),
        )
        locationRow = cur.fetchone()
        if not locationRow:
            print(f"Error: Store Location ID {location_id} does not exist.")
            return

        # Select all line items in the order
        cur.execute(
            "SELECT productID, quantity FROM orderItems WHERE orderID = ?;",
            (order_id,),
        )
        items = cur.fetchall()

        confirm = (
            input(
                f"Confirm return of Order #{order_id} ({len(items)} line item(s), "
                f"${total_price:.2f} on {order_date}) to Location {location_id}? (y/n): "
            )
            .strip()
            .lower()
        )
        if confirm != "y":
            print("Return cancelled.")
            return

        # Restores inventoryStock for each returned product at target location
        for prod_id, qty in items:
            cur.execute(
                """
                UPDATE inventoryStock
                SET quantityOnHand = quantityOnHand + ?
                WHERE productID = ? AND locationID = ?;
                """,
                (qty, prod_id, location_id),
            )
            if cur.rowcount == 0:
                cur.execute(
                    """
                    INSERT INTO inventoryStock (productID, locationID, quantityOnHand)
                    VALUES (?, ?, ?);
                    """,
                    (prod_id, location_id, qty),
                )

        # Update and deduct returned total from customer balance.
        cur.execute(
            """
            UPDATE customers
            SET custBalance = ROUND(MAX(0.00, custBalance - ?), 2)
            WHERE custID = ?;
            """,
            (total_price, cust_id),
        )

        # Delete the order (ON DELETE CASCADE removes its orderItems rows)
        cur.execute("DELETE FROM orders WHERE orderID = ?;", (order_id,))

        _conn.commit()
        print(
            f"Success! Returned Order #{order_id}, restored {len(items)} item(s) to "
            f"Location {location_id} ({locationRow[0]}), and updated Customer #{cust_id} balance."
        )

    except ValueError:
        _conn.rollback()
        print("Error: Order ID and Location ID must be integers.")
    except Error as e:
        _conn.rollback()
        print("Database error while processing return:", e)



# MENU OPTION 8: Update Product Price & Margin Audit (TRIGGERS)
# --------------------------------------------------------------
def setupPriceTriggers(_conn):
    #   Create priceLog table and price-guard/audit triggers if not already present.
    sql = """
    CREATE TABLE IF NOT EXISTS priceLog (
        logID INTEGER PRIMARY KEY AUTOINCREMENT,
        productID INTEGER NOT NULL,
        oldPrice DECIMAL(8, 2) NOT NULL,
        newPrice DECIMAL(8, 2) NOT NULL,
        priceDiff DECIMAL(8, 2) NOT NULL,
        pctChange DECIMAL(6, 2) NOT NULL,
        changedAt TEXT DEFAULT (DATETIME('now')),
        FOREIGN KEY (productID) REFERENCES products(productID) ON DELETE CASCADE
    );

    -- BEFORE UPDATE trigger: block retail prices below min wholesale cost
    CREATE TRIGGER IF NOT EXISTS trg_PreventBelowWholesale
    AFTER UPDATE OF productPrice ON products
    FOR EACH ROW
    WHEN NEW.productPrice < (
        SELECT MIN(S.wholesaleCost)
        FROM supply S
        WHERE S.productID = NEW.productID
    )
    BEGIN
        UPDATE products
        SET productPrice = OLD.productPrice WHERE productID = NEW.productID;
    END;

    -- AFTER trigger UPDATE: log price changes.
    CREATE TRIGGER IF NOT EXISTS trg_LogProductPriceChange
    AFTER UPDATE OF productPrice ON products
    FOR EACH ROW
    WHEN NEW.productPrice <> OLD.productPrice
    BEGIN
        INSERT INTO priceLog (productID, oldPrice, newPrice, priceDiff, pctChange)
        VALUES (
            NEW.productID,
            OLD.productPrice,
            NEW.productPrice,
            ROUND(NEW.productPrice - OLD.productPrice, 2),
            ROUND(((NEW.productPrice - OLD.productPrice) / OLD.productPrice) * 100.0, 2)
        );
    END;

    -- AFTER UPDATE trigger: apply trigger labeling clearance on discounts of 20% or more
    CREATE TRIGGER IF NOT EXISTS trg_TagClearanceItem
    AFTER UPDATE OF productPrice ON products
    FOR EACH ROW
    WHEN NEW.productPrice <= OLD.productPrice * 0.80
      AND OLD.productDescription NOT LIKE '%[CLEARANCE]%'
    BEGIN
        UPDATE products
        SET productDescription = productDescription || ' [CLEARANCE]'
        WHERE productID = NEW.productID;
    END;
    """
    _conn.executescript(sql)


def option8_priceUpdateAndAudit(_conn):
    # Update a product's price (firing BEFORE/AFTER triggers) and view priceLog.
    print("\n--- Option 8: Update Product Price & Margin Audit (Triggers) ---")

    try:
        setupPriceTriggers(_conn)
    except Error as e:
        print("Failed to initialize price audit triggers:", e)
        return

    try:
        product_id = int(input("Enter Product ID to update (e.g., 110): ").strip())
    except ValueError:
        print("Invalid Product ID. Please enter an integer.")
        return

    try:
        cur = _conn.cursor()
        # Show current retail price and minimum wholesale cost before updating
        cur.execute(
            """
            SELECT P.productName, P.productPrice,
                   (SELECT ROUND(MIN(S.wholesaleCost), 2)
                    FROM supply S
                    WHERE S.productID = P.productID) AS minWholesale
            FROM products P
            WHERE P.productID = ?;
            """,
            (product_id,),
        )
        prod_row = cur.fetchone()
        if not prod_row:
            print(f"No product found with Product ID {product_id}.")
            return

        prod_name, current_price, min_wholesale = prod_row
        wholesale_str = f"${min_wholesale:.2f}" if min_wholesale is not None else "N/A"
        print(f"Product: {prod_name}")
        print(f"Current Retail Price: ${current_price:.2f} | Min Wholesale Cost: {wholesale_str}")

        try:
            new_price = float(input("Enter New Retail Price ($): ").strip())
        except ValueError:
            print("Invalid price. Please enter a numeric value.")
            return

        if new_price < 0:
            print("Price cannot be negative.")
            return

        cur.execute(
            "UPDATE products SET productPrice = ? WHERE productID = ?;",
            (new_price, product_id),
        )
        _conn.commit()
        print(f"\nSuccess; Updated '{prod_name}' to ${new_price:.2f}.")

    except Error as e:
        _conn.rollback()
        print(f"\nTrigger Blocked Update {e}")

    try:
        cur = _conn.cursor()
        cur.execute(
            """
            SELECT L.logID, P.productID, P.productName,
                   L.oldPrice, L.newPrice, L.priceDiff, L.pctChange,
                   ROUND(L.newPrice - COALESCE(
                       (SELECT MIN(S.wholesaleCost) FROM supply S WHERE S.productID = P.productID), 0
                   ), 2) AS unitProfit,
                   L.changedAt
            FROM priceLog L
            JOIN products P ON L.productID = P.productID
            ORDER BY L.logID DESC
            LIMIT 10;
            """
        )
        logs = cur.fetchall()
        print("\n--- Recent Price Audit Log ---")
        print(
            f"{'LogID':<6} | {'ProdID':<6} | {'Product Name':<28} | {'Old $':>8} | "
            f"{'New $':>8} | {'Diff $':>8} | {'Change %':>8} | {'Type':<8} | {'Profit $':>8}"
        )
        print("-" * 108)
        if not logs:
            print("No price changes logged yet.")
        for row in logs:
            log_id, pid, pname, old_p, new_p, diff, pct, profit, _ = row
            change_type = "Discount" if diff < 0 else "Markup"
            print(
                f"{log_id:<6} | {pid:<6} | {pname[:28]:<28} | ${old_p:>7.2f} | "
                f"${new_p:>7.2f} | ${diff:>7.2f} | {pct:>7.2f}% | {change_type:<8} | ${profit:>7.2f}"
            )
    except Error as e:
        print("Database error reading priceLog:", e)



def displayMenu():
    print("\n==================================")
    print("Captain Clark's Store DBMS Menu")
    print("==================================")
    print("0. Exit")
    print("1. Search Products by Type & Price")
    print("2. View Store Inventory by Section")
    print("3. Low-Stock & Supplier Reorder Report")
    print("4. Register Customer & Create New Order")
    print("5. Place Customer Order and Deduct Stock (Transaction)")
    print("6. Restock Store Location (UPDATE)")
    print("7. Cancel/Delete Order (DELETE CASCADE)")
    print("8. Update Product Price and Margin Audit (Triggers)")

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
    "5": option5_addOrderItem,
    "6": option6_restockLocation,
    "7": option7_processReturn,
    "8": option8_priceUpdateAndAudit,
    }

    try:
        while True:
            displayMenu()
            choice = input("Select an option (0-8): ").strip()
            if choice == "0":
                print("Closing connection. ")
                break
            action = actions.get(choice)
            if action:
                action(conn)
            else:
                print("Try again. Select an option from 0-8: \n\n")
    finally:
        conn.close()
    closeConnection(conn, DB_FILE)

if __name__ == "__main__":
    main()
