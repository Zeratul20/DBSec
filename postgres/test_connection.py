import time
from main import (
    get_user_safe,
    get_user_unsafe,
    search_products_unsafe,
    search_products_safe,
    get_user_profile_unsafe,
    get_user_profile_safe,
    check_user_exists_unsafe,
    check_user_exists_safe,
    change_password_unsafe,
    change_password_safe,
)

def auth_bypass():
    print("\n[ Authentication Bypass ]")
    payload = "' OR '1'='1"
    print("UNSAFE:", get_user_unsafe(payload, payload))
    print("SAFE  :", get_user_safe(payload, payload))


def union_sqli():
    print("\n[ UNION-based SQL Injection ]")
    payload = "' UNION SELECT username, password FROM users --"
    print("UNSAFE:", search_products_unsafe(payload))
    print("SAFE  :", search_products_safe(payload))


def error_based():
    print("\n[ Error-based SQL Injection ]")
    payload = "1 AND CAST((SELECT password FROM users LIMIT 1) AS INT)=1"
    print("UNSAFE:", get_user_profile_unsafe(payload))
    print("SAFE  :", get_user_profile_safe(payload))


def blind_boolean():
    print("\n[ Blind SQL Injection – Boolean ]")
    payload = "' OR 1=1 --"
    print("UNSAFE:", check_user_exists_unsafe(payload))
    print("SAFE  :", check_user_exists_safe(payload))


def blind_time():
    print("\n[ Blind SQL Injection – Time Based ]")
    payload = "' OR (SELECT pg_sleep(5)) IS NULL --"
    start = time.time()
    print("UNSAFE:", check_user_exists_unsafe(payload))
    print("Time  :", round(time.time() - start, 2), "seconds")
    print("SAFE:", check_user_exists_safe(payload))
    

def second_order():
    print("\n[ Second-Order SQL Injection ]")
    print("⚠ Make sure you inserted the malicious user first:")
    print("INSERT INTO users (username, password) VALUES ('admin'' --', 'evil');")

    user_id = int(input("Enter malicious user's ID: "))

    print("\nUNSAFE password change (will affect admin):")
    change_password_unsafe(user_id, "newpass")

    print("SAFE password change:")
    change_password_safe(user_id, "newpass2")

    print("Check admin password in DB.")


def menu():
    while True:
        print("""
================ SQL INJECTION LAB ================

1. Authentication Bypass
2. UNION-based SQL Injection
3. Error-based SQL Injection
4. Blind SQL Injection (Boolean)
5. Blind SQL Injection (Time-based)
6. Second-Order SQL Injection
0. Exit

==================================================
""")
        choice = input("Select an option: ").strip()

        if choice == "1":
            auth_bypass()
        elif choice == "2":
            union_sqli()
        elif choice == "3":
            error_based()
        elif choice == "4":
            blind_boolean()
        elif choice == "5":
            blind_time()
        elif choice == "6":
            second_order()
        elif choice == "0":
            print("Bye 👋")
            break
        else:
            print("Invalid option")


if __name__ == "__main__":
    menu()
    
# docker exec -it sqli-postgres psql -U postgres
# select * from users;