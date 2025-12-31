from pymongo import MongoClient
from bson import ObjectId

# ---------------------------------------------------------------------------------------------
# Connection

def connect():
    client = MongoClient(
        host="localhost",
        port=27017,
        username="root",
        password="rootpassword",
        authSource="admin"
    )
    return client.test_db


# ---------------------------------------------------------------------------------------------
# Operator Injection

def login_unsafe(user_input, password_input):
    db = connect()
    query = {
        "username": user_input,
        "password": password_input
    }
    return db.users.find_one(query)

def login_safe(user_input, password_input):
    db = connect()
    query = {
        "username": str(user_input),
        "password": str(password_input)
    }
    return db.users.find_one(query)


# ---------------------------------------------------------------------------------------------
# Type Confusion

def get_user_data_unsafe(username):
    db = connect()
    return db.users.find_one({"username": username})

def get_user_data_safe(username):
    db = connect()
    if not isinstance(username, str):
        return "Invalid input type"
    return db.users.find_one({"username": username})


# ---------------------------------------------------------------------------------------------
# JavaScript Injection

def search_by_age_unsafe(age_input):
    db = connect()
    query = {"$where": f"this.age > {age_input}"}
    return db.users.find(query)

def search_by_age_safe(age_input):
    db = connect()
    try:
        age_val = int(age_input)
    except ValueError:
        return "Invalid age"
    return db.users.find({"age": {"$gt": age_val}})


# ---------------------------------------------------------------------------------------------
# Mass Assignment

def update_profile_unsafe(user_id, request_json):
    db = connect()
    db.users.update_one(
        {"_id": ObjectId(user_id)},
        {"$set": request_json}
    )

def update_profile_safe(user_id, request_json):
    db = connect()
    allowed_fields = ["email", "bio", "avatar_url"]
    update_data = {}

    for field in allowed_fields:
        if field in request_json:
            update_data[field] = request_json[field]

    if update_data:
        db.users.update_one(
            {"_id": ObjectId(user_id)},
            {"$set": update_data}
        )