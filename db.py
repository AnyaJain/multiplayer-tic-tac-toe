# connection string in application code
import csv
import mysql.connector

conn=mysql.connector.connect(host='localhost',user='root',password="123root",database='relational_data')
#need connection message?
#print('connected')

cursor=conn.cursor()


# no need to create table everytime! in mysql, but what about mongo ?
# MysSQL related functions
#insert funct (inserts all dets once a valid pic is found)
with open("batch_data.csv", "r") as file:
    reader=csv.DictReader(file)
    rows=list(reader)

def insert_RelData(row):
    cursor=conn.cursor() # do i have to create a cursor evrutime ??
    query="INSERT into users(uid,name,elo_rating,is_online)values({},'{}')".format(row['uid'],row['name'])
    cursor.execute(query)
    conn.commit()






#MongoDB related functions

#upsert funct, also does the face recog module have the conversion code?

