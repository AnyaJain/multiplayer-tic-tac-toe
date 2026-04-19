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
    ##### Installl the following dependencies
    * initialize a project by uv init?
    and change the install instructs to installl under current python env? ---> venv?
    * pip install requests
    * pip install pymongo python-dotenv

    #### MySQL:
    1. Create a .env file and add the following credentials as below:
    ```
    #enter the credentials
    mysql_host='localhost'  
    mysql_user='user_name'       
    mysql_password='your_password'
    ```
    Add the .env file to .gitignore
    ```
    echo ".env" >> .gitignore
    ```

    #### MongoBD:
    1. Create a cluster on MongoDB atlas with connection method : Driver
    2. Obtain the connection string during connection phase and set the access to either 0.0.0.0/0 (anywhere) or your specific IP
    3. Make a .env file and input the connection credentials as below:
    ```
    connnection_string=<str>
    username=<username>
    ```
    5. Create a .gitignore file if not already present. Add the .env file to .gitignore
    ```
    echo ".env" >> .gitignore
    ```
    ####
    Run this command on the terminal to set up docker to work on the project [ANYA & ARNAV!]
    ```
    docker-compose up--build
    ```
    if you don't haven't, then install package 'docker-compose-switch' to provide command 'docker-compose'
    ```
            
### dependencies to install for leader board server       
```
npm init -y
npm install express mysql2 cors
```

# Useful Resources
Shoutout slingacademy for actually useful mongodb tutorials

python scraper.py

uvicorn main:app --host 0.0.0.0 --port 8000
uvicorn main:app --timeout-keep-alive 60

mysql -u<usr> -p<pwd>
USE <db>
