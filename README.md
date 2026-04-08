[![Review Assignment Due Date](https://classroom.github.com/assets/deadline-readme-button-22041afd0340ce965d47ae6ef1cefeee28c7c493a6346c4f15d667ab976d596c.svg)](https://classroom.github.com/a/rd3t__9M)
# Introduction to Software Systems S26 
## Course Project: Identity-Verified Multiplayer Arena

The assignment is available [here](https://cs6201.github.io/s26/assets/Project.pdf).

[This](https://hackmd.io/@iss-spring-2026/S1WBWzzoWe) is where you can ask questions about it, for which you will receive answers [here](https://hackmd.io/@iss-spring-2026/ryZ_WGzibx).

README.md. Your repository must include a detailed README.md containing:
• Your database schemas and instructions for initialising them.
• The exact commands to start your web server and WebSocket services.
• Any assumptions made during development.

## PHASE 1

### DATABASE SCHEMA
* The relational data like name, uid, elo_rating and is_online are stored locally in table "users" in a MySQL database "relational_data".
* The images that are scraped from websites are stored in a MongoDB database hosted using a MongoDB instance = Atlas.
* Project in Atlas is named "Git restore will to live - Identity-Verified Multiplayer Arena"
* Cluster is FacialReconginitionCluster and the connection method is Drivers since we're using python.
    
    ### Instructions for initializing databases:
    #### MySQL:
    #### MongoBD:
    1. Create a cluster on MongoDB atlas with connection method : Driver
    2. Obtain the connection string during connection phase
    3. Install dependencies:
    ```
    pip install pymongo python-dotenv
    ```
    4. Make a .env file and input the connection credentials as below:
    ```
    connnection_string=<str>
    username=<username>
    ```
    5. Create a .gitignore file if not already present. Add the .env file to .gitignore
    ```
    echo ".env" >> .gitignore
    ```
    
            
            


