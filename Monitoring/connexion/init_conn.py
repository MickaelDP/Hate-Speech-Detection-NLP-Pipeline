from connexion.function import load_config, connexion_db,app
"""********************************************************************************************************************************************************
 * FILE          :  init_conn.py
 * ROLE          :  Initialization script for global app context and database engine
 * VERSION       :  2024 Refactor from Victor Matalonga (Original: June 2022 from Imen L’Hocine Mecerrem)
 ********************************************************************************************************************************************************"""

# load the config file
try:
    config = load_config("config")
    # for the layout testing
except FileNotFoundError:
    config = load_config("../config")


# extract the parameters of the connexion from the dictionary
HOST = config.get("Bdd_host")
USER = config.get("Bdd_login")
PASSWORD = config.get("Bdd_secret")
DATABASE = config.get("Bdd")

# connect to BDD
con = connexion_db(USER, PASSWORD, HOST, DATABASE)







