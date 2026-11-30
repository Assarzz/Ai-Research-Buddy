import sqlite3
import bcrypt

def verifyAccount(name,  password):
    account_dict = {
        "account_validity": False,
        "user_ID": "",
    }
    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("""
    SELECT password, id FROM users WHERE user_name=?
    """, (name,)
    )

    result = c.fetchone()
    
    conn.close()

    if result is None:
        return account_dict

    user_ID = result[1]    
    stored_hash = result[0]    

    try:
        account_dict["account_validity"] = bcrypt.checkpw(
            password.encode("utf-8"),
            stored_hash.encode("utf-8")
        )
    except ValueError:
        return account_dict
    
    account_dict["user_ID"] = user_ID

    return account_dict


