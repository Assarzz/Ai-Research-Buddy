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
        first_name TEXT NOT NULL,
        last_name TEXT NOT NULL,
        email TEXT UNIQUE,
        password TEXT
        );
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS files (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        file_name TEXT NOT NULL,
        file_data BLOB,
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

def add_user(user_name: str, first_name: str, last_name: str, email: str, password: str) -> bool:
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
            INSERT INTO users (user_name, first_name, last_name, email, password)
            VALUES (?, ?, ?, ?, ?)
            """, (user_name, first_name, last_name, email, password_hash)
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


def create_file(user_id, file_name, pdf_data: bytes):
    try:
        conn = sqlite3.connect("database.db")
        c = conn.cursor()

        print("test")
        print(user_id)
        print(file_name)
        print("Type:", type(pdf_data))
        print("Length:", len(pdf_data))
        print("First 20 bytes:", pdf_data[:20])

        c.execute("""
            SELECT file_data
            FROM files
            WHERE user_id = ? and file_name = ?
        """, (user_id, file_name))

        result = c.fetchone()


        if result is not None and result[0] is not None:
            conn.commit()
            conn.close()
            return

        print("not exist")
        
        if result is None:
            c.execute("""
            INSERT OR REPLACE INTO files (user_id, file_name, file_data)
            VALUES (?,?,?)
            """, (user_id, file_name, sqlite3.Binary(pdf_data))
            )

            inserted_row = c.lastrowid

            print("Rows inserted:", c.rowcount)
            # user_id INTEGER NOT NULL,
            # file_name TEXT NOT NULL,
            # file_data BLOB,
        else:
            c.execute("""
            UPDATE files set file_data = ?
                WHERE user_id = ? AND file_name = ?
            """, (sqlite3.Binary(pdf_data), user_id, file_name)
            )

            inserted_row = c.lastrowid

            print("Rows inserted:", c.rowcount)


        conn.commit()
        conn.close()
    except Exception as e:
        print("Error:", e)
        conn.close()
        return False


def get_file(user_id, file_name) -> bytes:
    try:

        conn = sqlite3.connect("database.db")
        c = conn.cursor()

        c.execute("""
        SELECT file_data FROM files WHERE user_id=? AND file_name=?
        """, (user_id, file_name)
        )

        data = c.fetchone()
        conn.commit()
        conn.close()
        return data[0]
    except Exception as e:
        print("Error:", e)
        conn.close()
        return False
    return False
        

def get_all_files(user_id):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, file_name
        FROM files
        WHERE user_id = ?
        AND LOWER(file_name) LIKE '%.pdf'
    """, (user_id,))

    pdfs = cursor.fetchall()
    conn.close()

    return pdfs


def remove_file(user_id, file_id):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
        DELETE
        FROM files
        WHERE user_id = ?
        AND id = ?
    """, (user_id, file_id))

    conn.commit()

    conn.close()


if __name__ == "__main__":
    init_database()


