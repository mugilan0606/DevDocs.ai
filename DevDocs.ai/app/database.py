from werkzeug.security import generate_password_hash, check_password_hash
from . import mongo  # Import global Mongo instance
import datetime
import jwt
from .config import Config

def fetch_user_data(username):
    """Retrieve user data from MongoDB by username."""
    user = mongo.db.users.find_one({"username": username})
    if user is None:
        return None
    return user

def register_user(username, password):
    """Register a new user in MongoDB"""
    if not username or not password:
        return {"error": "Username and password are required"}, 400

    # Check if user exists
    if fetch_user_data(username):
        return {"error": "User already exists"}, 400

    hashed_password = generate_password_hash(password)
    mongo.db.users.insert_one({"username": username, "password": hashed_password})

    return {"message": "User registered successfully!"}, 201

def generate_jwt_token(username):
    """Generate a JWT token."""
    token = jwt.encode(
        {
            'username': username,
            'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=1)
        },
        Config.SECRET_KEY,
        algorithm='HS256'
    )
    return token

def authenticate_user(username, password):
    """Authenticate user and return JWT token."""
    user = fetch_user_data(username)
    if not user:
        return {"error": "User not found"}, 404

    if not check_password_hash(user['password'], password):
        return {"error": "Invalid credentials"}, 401

    token = generate_jwt_token(username)
    return {"token": token, "success": True}, 200

def get_user_from_token(token):
    """Decode JWT token and return user data."""
    try:
        decoded_data = jwt.decode(token, Config.SECRET_KEY, algorithms=["HS256"])
        return decoded_data
    except jwt.ExpiredSignatureError:
        return {"error": "Token has expired!"}
    except jwt.InvalidTokenError:
        return {"error": "Invalid token!"}
    
def create_product_in_db(product_name, product_description, product_members, product_owner):
    """Create a product in MongoDB"""
    if not isinstance(product_members, list):
        return {"error": "Product members should be a list"}, 400
    
    if not product_name:
        return {"error": "Product Name is required"}, 400
    
    # Check if product already exists
    if mongo.db.products.find_one({"product_name": product_name}):
        return {"error": "Product already exists"}, 400
    
    # Fetch all usernames from users collection
    all_users = mongo.db.users.find({}, {"username": 1, "_id": 0})
    user_list = [user['username'] for user in all_users]

    # Check if all product members are registered users
    for member in product_members:
        if member not in user_list:
            return {"error": f"User {member} not registered with DevDocs"}, 400
    
    if product_owner in product_members:
        return {"error": "Product owner cannot be in product members list"}, 400
    
    product_data = {
        "product_name": product_name,
        "product_description": product_description,
        "product_members": product_members,
        "product_owner": product_owner
    }

    mongo.db.products.insert_one(product_data)
    return {"message": "Product created successfully!"}, 201

def update_product_in_db(product_name, product_description, product_members, product_owner):
    """Update a product in MongoDB"""
    
    product = mongo.db.products.find_one({"product_name": product_name})
    if not product:
        return {"error": "Product not found"}, 404

    # Check if the current user is the product owner
    if product['product_owner'] != product_owner:
        return {"error": "Only the product owner can update the product"}, 403
    
    if not product_name:
        return {"error": "Product Name is required"}, 400

    # Check if the new data is the same as the existing data
    if (product['product_description'] == product_description and
        product['product_members'] == product_members):
        return {"message": "No changes detected in the product data"}, 200
        
    # Fetch all usernames from users collection
    all_users = mongo.db.users.find({}, {"username": 1, "_id": 0})
    user_list = [user['username'] for user in all_users]

    # Check if all product members are registered users
    for member in product_members:
        if member not in user_list:
            return {"error": f"User {member} not registered with DevDocs"}, 400

    if product_owner in product_members:
        return {"error": "Product owner cannot be in product members list"}, 400
    
    update_data = {
        "product_description": product_description,
        "product_members": product_members,
    }

    mongo.db.products.update_one({"product_name": product_name}, {"$set": update_data})
    return {"message": "Product updated successfully!"}, 200

def delete_product_in_db(product_name, product_owner):
    """Delete a product from MongoDB"""
    product = mongo.db.products.find_one({"product_name": product_name})
    if not product:
        return {"error": "Product not found"}, 404
    
    # Check if the current user is the product owner
    if product['product_owner'] != product_owner:
        return {"error": "Only the product owner can delete the product"}, 403

    if not product_name:
        return {"error": "Product Name is required"}, 400

    mongo.db.products.delete_one({"product_name": product_name})
    return {"message": "Product deleted successfully!"}, 200

def get_products_from_db(username):
    """Get all products from MongoDB"""
    products_as_owners = mongo.db.products.find({"product_owner": username}, {"_id": 0})
    products_as_members = mongo.db.products.find({"product_members": {"$in": [username]}}, {"_id": 0})
    if products_as_owners.count() == 0 and products_as_members.count() == 0:
        return {"error": "No products found for the user"}, 404
    products = list(products_as_owners) + list(products_as_members)
    product_list = list(products)
    return product_list

def get_products_details_from_db(username, product_name):
    """Get details of a specific product from MongoDB"""
    product = mongo.db.products.find_one({"product_name": product_name},{"_id": 0})
    if not product:
        return None
    if username not in product['product_members'] and username != product['product_owner']:
        return None
    return product