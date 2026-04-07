import csv
import requests
from PIL import Image
from io import BytesIO


with open("batch_data.csv", "r") as file:
    reader=csv.DictReader(file)
    rows=list(reader)

for row in rows:
    uid=row['uid']
    url=row['url']
    # send get request to
    get_request_argument=f"{url}/images/pfp.jpg"
    #added timeout to handle connection time-outs ??
    
    '''handle : Your pipeline must handle HTTP 404 responses, connection time-outs, and missing images gracefully. A failure on one student must not crash the entire script.'''
    try:
        response=requests.get(get_request_argument,timeout=5)
        response.raise_for_status()  # needed for 404 and code errors
        image=response.content

        #insert all rel data into mysql by giving the row, give the row to mongo and image funct to calc the binary data
        


    except requests.exceptions.Timeout:
        print("Request timed out")
        continue
    except requests.exceptions.ConnectionError:
        print("Connection Error")
        continue
    except requests.exceptions.HTTPError as e:
        print("HTTP error:",e)
        continue
    except requests.exceptions.RequestException as e:
        print("Something went wrong")
        continue 
    
    except Exception:
        print("invalid image")
        continue

