from pymongo import MongoClient
from bson import ObjectId
from main import (
    connect,
    login_unsafe,
    login_safe,
    get_user_data_unsafe,
    get_user_data_safe,
    search_by_age_unsafe,
    search_by_age_safe,
    update_profile_unsafe,
    update_profile_safe,
    login_safe,
    login_safe,
    login_safe,
    login_safe,
    login_safe,
)

def operator_injection():
    print("\n[ Operator Injection ]")
    payload = {"$ne": None}
    print("UNSAFE:", login_unsafe(payload, payload))
    print("SAFE  :", login_safe(payload, payload))

def type_confusion():
    print("\n[ Type Confusion ]")
    print("UNSAFE:", get_user_data_unsafe([]))
    print("SAFE  :", get_user_data_safe([]))

def javascript_injection():
    print("\n[ JavaScript Injection ]")
    print("UNSAFE:")
    for u in search_by_age_unsafe("10; return true"):
        print(" -", u["username"])

    print("SAFE:")
    print(search_by_age_safe("10; return true"))

def mass_assignment():
    print("\n[ Mass Assignment ]")
    alice = connect().users.find_one({"username": "alice"})
    alice_id = str(alice["_id"])

    payload = {
        "email": "hacker@evil.com",
        "role": "admin",
        "is_superuser": True
    }

    print("Applying UNSAFE update...")
    update_profile_unsafe(alice_id, payload)
    print("Admin after UNSAFE:", connect().users.find_one({"_id": ObjectId(alice_id)}))
    bob = connect().users.find_one({"username": "bob"})
    bob_id = str(bob["_id"])
    payload = {
        "email": "hacker2@evil.com",
        "role": "admin",
        "is_superuser": True
    }
    print("\nApplying SAFE update...")
    update_profile_safe(bob_id, payload)
    print("Admin after SAFE:", connect().users.find_one({"_id": ObjectId(bob_id)}))


# ---------------------------------------------------------------------------------------------
# Menu

def menu():
    while True:
        print("""
================ MongoDB Injection Lab ================
1. Operator Injection
2. Type Confusion
3. JavaScript Injection
4. Mass Assignment
0. Exit
======================================================
""")
        choice = input("Select an option: ")

        if choice == "1":
            operator_injection()
        elif choice == "2":
            type_confusion()
        elif choice == "3":
            javascript_injection()
        elif choice == "4":
            mass_assignment()
        elif choice == "0":
            break
        else:
            print("Invalid option")


# ---------------------------------------------------------------------------------------------

if __name__ == "__main__":
    menu()
    
    
# docker exec -it sqli-mongo mongosh -u root -p rootpassword --authenticationDatabase admin
# use test_db
# db.users.find().pretty()