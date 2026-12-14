import os, mysql.connector
from dotenv import load_dotenv
load_dotenv()

def run(sql, args=()):
    con = mysql.connector.connect(host=os.getenv("MYSQL_HOST"), user=os.getenv("MYSQL_USER"),
        password=os.getenv("MYSQL_PASSWORD"), database=os.getenv("MYSQL_DATABASE"))
    try:
        cur = con.cursor(dictionary=True)
        cur.execute(sql, args)
        rows = cur.fetchall() if cur.with_rows else []
        con.commit()
        return rows
    finally:
        con.close()
