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

def menuOption1(_conn):
    print("Testing Menu Option 1 ")

def menuOption2(_conn):
    print("Testing Menu Option 2")

def menuOption3(_conn):
    print("Testing Menu Option 3")

def menuOption4(_conn):
    print("Testing Menu Option 4")

def menuOption5(_conn):
    print("Testing Menu Option 5")

def menuOption6(_conn):
    print("Testing Menu Option 6")

def menuOption7(_conn):
    print("Testing Menu Option 7")

def menuOption8(_conn):
    print("Testing Menu Option 8")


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

    if conn is None:
        return

    if conn is not None:
        with conn:
            mainMenu(conn)
        closeConnection(conn, database)

    closeConnection(conn, database)

if __name__ == "__main__":
    main()
