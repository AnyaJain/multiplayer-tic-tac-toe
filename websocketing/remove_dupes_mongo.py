from pymongo import MongoClient
import os

# Connect to MongoDB (using your existing setup)
mongo_client = MongoClient(os.getenv("connection_string"))
images_col = mongo_client["ImgAssetStorage_DB"]["results"]

def remove_duplicate_images():
    print("Scanning for duplicate UIDs...")
    
    seen_uids = set()
    duplicate_ids = []

    # Only fetch _id and uid to save memory and speed up the query
    for doc in images_col.find({}, {"_id": 1, "uid": 1}):
        uid = doc.get("uid")
        
        if uid in seen_uids:
            # If we already have this UID, mark this specific document's _id for deletion
            duplicate_ids.append(doc["_id"])
        else:
            # First time seeing this UID, add it to our set to keep it
            seen_uids.add(uid)

    if not duplicate_ids:
        print("No duplicates found. Database is clean.")
        return

    print(f"Found {len(duplicate_ids)} duplicate images. Deleting...")
    
    # Delete all identified duplicates in a single batch query
    result = images_col.delete_many({"_id": {"$in": duplicate_ids}})
    
    print(f"Successfully deleted {result.deleted_count} duplicate records.")
    print(f"Total unique UIDs remaining: {len(seen_uids)}")

# Run the cleanup
remove_duplicate_images()