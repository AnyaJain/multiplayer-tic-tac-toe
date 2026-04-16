import csv
import requests
from PIL import Image
from io import BytesIO

from db import MongDB  #import class
db=MongDB() #create a database

from db import insert_RelData

#to ensure that you don't go too long without seeing any prints
conseq_successes = 0
conseq_std = 10

print("============ SCRAPER START =======")
with open("batch_data.csv", "r") as file:
    reader=csv.DictReader(file)
    rows=list(reader)

for row in rows:
    uid=row['uid']
    url=row['website_url']
    about_url = f"{url}"
    # send get request to
    get_request_argument=f"https://{about_url}/images/pfp.jpg"
    #added timeout for connection time-outs
    
    '''handle : Your pipeline must handle HTTP 404 responses, connection time-outs, and missing images gracefully. A failure on one student must not crash the entire script.'''
    try:
        response=requests.get(get_request_argument,timeout=5)
        response.raise_for_status()  # needed for 404 and code errors
        image=response.content #raw bytes
        # print(f"{uid} SUCCESSFULL")
        try:
            Image.open(BytesIO(response.content)).verify()
            
        except Exception:
            print(f"{uid} Invalid image, skipping")
            conseq_successes = 0
            continue
        
        # inserting uid and image binary data un form of bytes 
        db.insert_result(uid,image)
        insert_RelData(row)

        conseq_successes+=1
        if (conseq_successes!=0 and conseq_successes%conseq_std==0):
            print(f"{conseq_std} consecutive succesfull added")
        
        #insert all rel data into mysql by giving the row, give the row to mongo and image funct to calc the binary data

        #Accepts either raw bytes or a Base64-encoded string

    except requests.exceptions.Timeout:
        print("Request timed out")
        conseq_successes = 0
        continue
    except requests.exceptions.ConnectionError:
        print("Connection Error")
        conseq_successes = 0
        continue
    except requests.exceptions.HTTPError as e:
        print("HTTP error:",e)
        conseq_successes = 0
        continue
    except requests.exceptions.RequestException as e:
        print(f"Something went wrong. error:{e}")
        conseq_successes = 0
        continue 
    except Exception as e:
        print(f"[{uid}]invalid image, error {e} url: https://{url}")
        conseq_successes = 0
        continue

print("============ SCRAPER END =======")