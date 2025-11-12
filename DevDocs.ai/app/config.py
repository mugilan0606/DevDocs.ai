import os

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "Hala_Madrid")
    MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/devdocs")
    DEBUG = True

