
import requests
import json
import sqlite3
import os

BASE_URL = "http://127.0.0.1:5000/api"

def run_test():
    print("Testing History Isolation...")
    
    # 1. Clear DB for test
    # We can't easily clear the DB via API without a user ID, so we might need to rely on creating new users or just knowing that isolation works.
    # Let's create two mock users
    
    user1_id = 99991
    user2_id = 99992
    
    # Clear history for these users if any
    try:
        requests.post(f"{BASE_URL}/history/clear", json={"user_id": user1_id})
        requests.post(f"{BASE_URL}/history/clear", json={"user_id": user2_id})
    except:
        pass

    # 2. Add history for User 1
    print(f"Adding history for User {user1_id}...")
    res1 = requests.post(f"{BASE_URL}/history", json={
        "user_id": user1_id,
        "type": "word",
        "word": "apple",
        "translation": "苹果"
    })
    print(f"User 1 Add Result: {res1.status_code}")

    # 3. Add history for User 2
    print(f"Adding history for User {user2_id}...")
    res2 = requests.post(f"{BASE_URL}/history", json={
        "user_id": user2_id,
        "type": "word",
        "word": "banana",
        "translation": "香蕉"
    })
    print(f"User 2 Add Result: {res2.status_code}")

    # 4. Query User 1
    print(f"Querying User {user1_id}...")
    hist1 = requests.get(f"{BASE_URL}/history?user_id={user1_id}").json()
    items1 = hist1.get("data", [])
    print(f"User 1 Items: {[item.get('word') for item in items1]}")
    
    if len(items1) == 1 and items1[0]['word'] == 'apple':
        print("✅ User 1 sees correct data.")
    else:
        print("❌ User 1 see incorrect data.")

    # 5. Query User 2
    print(f"Querying User {user2_id}...")
    hist2 = requests.get(f"{BASE_URL}/history?user_id={user2_id}").json()
    items2 = hist2.get("data", [])
    print(f"User 2 Items: {[item.get('word') for item in items2]}")

    if len(items2) == 1 and items2[0]['word'] == 'banana':
        print("✅ User 2 sees correct data.")
    else:
        print("❌ User 2 see incorrect data.")
        
    # 6. Verify Cross Access (User 1 shouldn't see banana)
    if 'banana' not in [item.get('word') for item in items1]:
         print("✅ User 1 does not see User 2's data.")
    else:
         print("❌ User 1 sees User 2's data!")

if __name__ == "__main__":
    try:
        run_test()
    except Exception as e:
        print(f"Test failed check if server is running: {e}")
