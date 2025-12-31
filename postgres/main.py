import psycopg2
import time
from tabulate import tabulate

def connect():
    conn = psycopg2.connect(
        dbname="postgres",
        user="postgres",
        password="secret",
        host="localhost",   # docker service name
        port=5432
    )
    cursor = conn.cursor()
    return cursor, conn

def get_user_unsafe(username, password):
    cursor, _ = connect()
    query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"
    
    cursor.execute(query)
    return cursor.fetchall()

def get_user_safe(username, password):
    cursor, _ = connect()
    query = "SELECT * FROM users WHERE username = %s AND password = %s"
    
    cursor.execute(query, (username, password,)) 
    return cursor.fetchall()

# ---------------------------------------------------------------------------------------------
#Union-Based
def search_products_unsafe(search_term):
    cursor, _ = connect()
    # VULNERABILITY: User input is directly formatted into the string
    # Attack Payload: ' UNION SELECT username, password FROM users --
    query = f"SELECT name, description FROM products WHERE name LIKE '{search_term}%'"
    
    cursor.execute(query)
    return cursor.fetchall()

def search_products_safe(search_term):
    cursor, _ = connect()
    # FIX: Use %s placeholder. The database treats the input strictly as data.
    query = "SELECT name, description FROM products WHERE name LIKE %s"
    
    # Note: We add the wildcard % in Python, not in the SQL string
    cursor.execute(query, (f"{search_term}%",)) 
    return cursor.fetchall()

# ---------------------------------------------------------------------------------------------
#Error-Based
def get_user_profile_unsafe(user_id):
    cursor, _ = connect()
    # VULNERABILITY: 1. Injection point exists. 2. We return the raw error to the user.
    # Attack Payload: 1' AND CAST((SELECT password FROM users LIMIT 1) AS INT) = 1 --
    # Result: DB Error "invalid input syntax for type integer: 'secretpassword'"
    query = f"SELECT * FROM users WHERE id = {user_id}"
    
    try:
        cursor.execute(query)
        return cursor.fetchone()
    except Exception as e:
        # 🚨 BAD PRACTICE: Revealing raw database errors to the client
        return f"Database Error: {str(e)}"
    
def get_user_profile_safe(user_id):
    cursor, _ = connect()
    # FIX 1: Parameterize the query
    query = "SELECT * FROM users WHERE id = %s"
    
    try:
        cursor.execute(query, (user_id,))
        return cursor.fetchone()
    except Exception as e:
        # FIX 2: Log the actual error internally, show a generic message to user
        print(f"Internal Log: {e}") 
        return "An error occurred. Please try again."
    
# ---------------------------------------------------------------------------------------------
#Blind SQLi

def check_user_exists_unsafe(username):
    cursor, _ = connect()
    # VULNERABILITY: Injection allows changing the WHERE logic
    # Attack Payload (Boolean): ' OR 1=1 -- (Always returns True)
    # Attack Payload (Time): ' OR (SELECT pg_sleep(10)) IS NOT NULL --
    query = f"SELECT id FROM users WHERE username = '{username}'"
    
    cursor.execute(query)
    result = cursor.fetchone()
    
    # The application "leaks" info by behaving differently based on the result
    if result:
        return "User exists!"
    else:
        return "User not found."
    
def check_user_exists_safe(username):
    cursor, _ = connect()
    # FIX: Parameterization prevents the logic injection.
    # The payload "' OR 1=1" is treated as a username string literal, which won't match.
    query = "SELECT id FROM users WHERE username = %s"
    
    cursor.execute(query, (username,))
    result = cursor.fetchone()
    
    if result:
        return "User exists!"
    else:
        return "User not found."
        
# ---------------------------------------------------------------------------------------------
#Second-Order

# SCENARIO: A user updates their own password.
# The app gets the current username from the session/database, then runs an update.

def change_password_unsafe(user_id, new_password):
    cursor, conn = connect()
    # Step 1: Get the username associated with the ID (e.g., from session)
    # Suppose the attacker previously registered as: admin' -- 
    cursor.execute("SELECT username FROM users WHERE id = %s", (user_id,))
    current_username = cursor.fetchone()[0] 
    
    # current_username is now: admin' -- 
    
    # Step 2: VULNERABILITY happens here. 
    # The developer trusts data coming from the DB, thinking it's safe.
    # Resulting Query: UPDATE users SET password = '...' WHERE username = 'admin' -- '
    query = f"UPDATE users SET password = '{new_password}' WHERE username = '{current_username}'"
    
    cursor.execute(query)
    conn.commit()
    
def change_password_safe(user_id, new_password):
    cursor, conn = connect()
    # Step 1: Get username (Same as above)
    cursor.execute("SELECT username FROM users WHERE id = %s", (user_id,))
    current_username = cursor.fetchone()[0]
    
    # Step 2: FIX - Always parameterize, even if data comes from your own database!
    query = "UPDATE users SET password = %s WHERE username = %s"
    
    cursor.execute(query, (new_password, current_username))
    conn.commit()