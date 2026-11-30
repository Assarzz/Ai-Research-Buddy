import sqlite3
import uuid
import bcrypt
import db.validate as validate
from db import empirical_standards

def init_database():
    # Creates a connection to the db, will create a db if it does not already exist
    conn = sqlite3.connect("database.db")

    # Create a cursor
    c = conn.cursor()

    # Creates a table first time the code is run
    c.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_name TEXT NOT NULL,
        email TEXT UNIQUE,
        password TEXT
        );
    """)



    c.execute("""
    CREATE TABLE IF NOT EXISTS files (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        file_name TEXT NOT NULL,
        UNIQUE(user_id, file_name),
        FOREIGN KEY (user_id) REFERENCES users(id)
        );
    """)

    c.execute("""
              CREATE TABLE IF NOT EXISTS user_criteria 
              (id INTEGER PRIMARY KEY AUTOINCREMENT,
              user_id INTEGER NOT NULL,
              file_id INTEGER NOT NULL,
              criterion TEXT NOT NULL,
              explanation TEXT,
              verdict TEXT,
              FOREIGN KEY (user_id) REFERENCES users(id),
              FOREIGN KEY (file_id) REFERENCES files(id)
                );
    """)


    c.execute("""
    CREATE TABLE IF NOT EXISTS empirical_standards (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        standard TEXT NOT NULL
        );
    """)


    # Create a chat_id with chat_id = str(uuid.uuid4())
    c.execute("""
    CREATE TABLE IF NOT EXISTS chats (
        chat_id TEXT PRIMARY KEY,
        title TEXT,
        sent TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        last_upd DATETIME
        );
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS chat_logs (
        id INTEGER PRIMARY KEY,
        chat_id TEXT NOT NULL,
        user TEXT NOT NULL,
        sent TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        message TEXT NOT NULL,
        FOREIGN KEY (chat_id) REFERENCES chats(chat_id)
        );
    """)

    # Commit commands {.execute()} to db
    conn.commit()

    # Close connection
    conn.close()

    #creates empirical standards in database
    empirical_standards.init_empirical_standards()

def add_user(user_name: str, email: str, password: str) -> bool:
    # Validate password and emil format
    if validate.validate_email(email):
        raise ValueError("Invalid email address")

    if validate.validate_password(password):
        raise ValueError(
            "Password must be at least 8 characters long and contain at least one of each: "
            "uppercase, lowercase, and special characters."
        )
    
    # Creates salt + hash for password
    password_hash = bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt()
    ).decode("utf-8")
    
    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    try:
        c.execute("""
            INSERT INTO users (user_name, email, password)
            VALUES (?, ?, ?)
            """, (user_name, email, password_hash)
                  )
    except Exception as e:
        print("Error:", e)
        conn.close()
        return False


    conn.commit()
    conn.close()
    return True


def save_msg(chat_id, message):
    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("""
    INSERT INTO chat_logs (chat_id, message) 
    VALUES (?,?)
    """, (chat_id, message)
    )

    conn.commit()
    conn.close()


if __name__ == "__main__":
    init_database()
