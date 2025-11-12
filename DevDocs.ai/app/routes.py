from flask import Blueprint, request, jsonify
from .database import register_user, authenticate_user, create_product_in_db, update_product_in_db, delete_product_in_db,get_products_from_db, get_products_details_from_db
from .helpers import token_required

main = Blueprint('main', __name__)

@main.route('/register', methods=['POST'])
def register():
    """Route for user registration"""
    try:
        user_details = request.json
        username = user_details.get('username')
        password = user_details.get('password')
        print(username, password)
        response, status_code = register_user(username, password)
        return jsonify(response), status_code

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@main.route('/login', methods=['POST'])
def login():
    """Route for user authentication and token generation."""
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')

        response, status_code = authenticate_user(username, password)
        return jsonify(response), status_code

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@main.route('/create-product', methods=['POST'])
@token_required
def create_product(current_user):
    """Route to create a product."""
    try:
        product_details = request.json
        product_name = product_details.get('product_name')
        product_description = product_details.get('product_description')
        product_members = product_details.get('product_members')
        response, status_code = create_product_in_db(
            product_name,
            product_description,
            product_members,
            current_user
        )
        return jsonify(response), status_code
    except Exception as e:
        return jsonify({"error": str(e)}), 400  

@main.route('/update-product', methods=['POST'])
@token_required
def edit_product(current_user):
    """Route to edit a product."""
    try:
        product_details = request.json
        product_name = product_details.get('product_name')
        product_description = product_details.get('product_description')
        product_members = product_details.get('product_members')
        response, status_code = update_product_in_db(
            product_name,
            product_description,
            product_members,
            current_user
        )
        return jsonify(response), status_code
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@main.route('/delete-product', methods=['POST'])
@token_required
def delete_product(current_user):
    """Route to delete a product."""
    try:
        product_details = request.json
        product_name = product_details.get('product_name')
        response, status_code = delete_product_in_db(
            product_name,
            current_user
        )
        return jsonify(response), status_code
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@main.route('/product', methods=['GET'])
@token_required
def get_products(current_user):
    """Route to get all products."""
    try:
        product_data= get_products_from_db(current_user)
        return jsonify(product_data), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@main.route('/product/<name>', methods=['GET'])
@token_required
def get_product_details(current_user, name):
    """Route to get details of a specific product."""
    try:
        product_data = get_products_details_from_db(current_user, product_name=name)
        if product_data:
            return jsonify(product_data), 200
        else:
            return jsonify({"error": "Product not found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@main.route('/secure-data', methods=['GET'])
@token_required
def secure_data(current_user):
    """A protected API that requires authentication"""
    return jsonify({
        "message": "This is protected data",
        "user": current_user
    }), 200     