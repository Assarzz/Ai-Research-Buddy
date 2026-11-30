import sqlite3


def fetch_empirical_standards():
    
    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("""
    SELECT standard FROM empirical_standards
    """ )
    
    result = c.fetchall()
    conn.close()
    
    j = 0
    for i in result:
        result[j] = i[0]
        j = j + 1
    print(result)

    return result

def fetch_criteria(user_ID):
    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("""
    SELECT criterion, id, explanation, verdict FROM user_criteria WHERE user_id=?
    """, (user_ID,)
        )
    
    result = c.fetchall()
    conn.close()
    toReturn = []
    for i in result:
        toReturn.append({"criterion": i[0], "id": i[1], "explanation":i[2], "verdict": i[3] })

    return toReturn

def add_criterion(user_id: int,criterion: str) -> int:
    """We return the new criterion id so that when this gets called in the frontend, we don't have to run a separate command to get it"""
    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    try:
        c.execute("""
            INSERT INTO user_criteria (user_id, criterion, explanation, verdict)
            VALUES (?, ?, NULL, NULL)
            RETURNING id
            """, (user_id, criterion)
                  )
        new_id = c.fetchone()[0]
    except Exception as e:
        print("Error:", e)
        conn.close()
        return -1
    conn.commit()
    conn.close()
    return new_id

def update_criterion(id: int,criterion: str, explanation: str, verdict: str):
    """Update the criterion in the database with the potentially new criterion text, llm explanation and llm verdict"""
    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    try:
        c.execute("""
            UPDATE user_criteria 
            SET criterion = ?, explanation = ?, verdict = ?
            WHERE id = ?
            """, (criterion, explanation, verdict, id)
                  )
    except Exception as e:
        print("Error:", e)
        conn.close()
        return False
    conn.commit()
    conn.close()
    return True

def print_criterion():
        conn = sqlite3.connect("database.db")
        c = conn.cursor()
        c.execute("""SELECT * FROM user_criteria""")
        
        result = c.fetchall()
        conn.close()
        print(result)

def print_users():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute("""SELECT * FROM users""")
    
    result = c.fetchall()
    conn.close()
    print(result)

def print_empirical_standards():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute("""SELECT * FROM empirical_standards""")
    
    result = c.fetchall()
    conn.close()
    print(result)

if __name__ == "__main__":
    print("---------Empirical Standards---------")
    print_empirical_standards()    
    print("---------Criteria for User ID 3---------")
    print(fetch_criteria(3))
    print("---------Criterion----------")
    print_criterion()
    print("---------Users---------------")
    print_users()
    print("---------Standards List--------")
    print(fetch_empirical_standards())