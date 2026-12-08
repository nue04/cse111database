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

def mainMenu(_conn):
    while True:
        print("\n==================================")
        print("Captain Clark's Store DBMS - Menu")
        print("\n==================================")
        print("0. Exit")
        choice = int(input("Select an option: ")).strip()

        if choice == 0:
            break
        else:
            print("Invalid option. Please try again.\n")


def main():
    database = DB_FILE

    # create a database connection
    conn = openConnection(database)
    with conn:
        create_View1(conn)
        Q1(conn)

        create_View2(conn)
        Q2(conn)

        Q3(conn)

        create_View4(conn)
        Q4(conn)

        Q5(conn)
        Q6(conn)
        Q7(conn)
        Q8(conn)
        Q9(conn)

        create_View10(conn)
        Q10(conn)

        create_View111(conn)
        create_View112(conn)
        Q11(conn)

        Q12(conn)
        Q13(conn)
        Q14(conn)
        Q15(conn)

    closeConnection(conn, database)

if __name__ == "__main__":
    main()
