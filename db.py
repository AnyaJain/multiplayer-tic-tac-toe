import csv

from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ConfigurationError

from dotenv import load_dotenv
import os #used to read env variables
load_dotenv() #this loads .env file

def seed_from_csv():
    pass
# temporarily here, while seed_from_csv not defined elsewhere.

class MongDB:
    def __init__(self):
        connection_string=os.getenv("MONGO_URI")
        if not connection_string: #error handling
            raise ValueError("Connection string not set")
        
        self.client=MongoClient(connection_string)
        self.db=self.client["ImgAssetStorage_DB"]
        self.collection=self.db["results"]

    # When this function is called, an insertion is made to the MongoDB database
    def insert_result(self,uid:str,image:bytes):
        self.collection.update_one(
            {"uid": uid}, #find by uid
            {"$set": {
                "uid":uid,
                "image_bytes":image
                }
            },
            upsert=True #if doesn't exist, insert
        )

#connecting mysql
import mysql.connector

# MysSQL related functions




#insert funct (inserts all dets once a valid pic is found)
def insert_RelData(row:dict):
    conn = mysql.connector.connect(
    host=os.getenv('mysql_host'),
    user=os.getenv('mysql_user'),
    password=os.getenv('mysql_password'),
    database=os.getenv('mysql_database'))
    
    try:
        cursor=conn.cursor()
        query="INSERT into users(uid,name)values(%s,%s)"
        cursor.execute(query,(row['uid'],row['name']))
        conn.commit()
    except Exception as e:
        print(f"MySQL insert failed for {row['uid']}:{e}")
    finally:
        cursor.close()
        conn.close()        

def get_user_details(uid: str):
    conn = mysql.connector.connect(
        host=os.getenv('mysql_host'),
        user=os.getenv('mysql_user'),
        password=os.getenv('mysql_password'),
        database=os.getenv('mysql_database')
    )
    cursor = conn.cursor(dictionary=True) # dictionary=True makes it easy to access user['name']
    
    query = "SELECT name, elo_rating FROM users WHERE uid = %s"
    cursor.execute(query, (uid,))
    result = cursor.fetchone()
    
    cursor.close()
    conn.close()
    return result

if __name__ == "__main__":
    print("--- SEEDER STARTING ---")
    try:
        seed_from_csv() # Or whatever you named your seeding function
        print("--- SEEDING COMPLETE ---")
    except Exception as e:
        print(f"!!! SEEDING FAILED: {e}")