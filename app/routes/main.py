from flask import Blueprint, render_template, jsonify

main = Blueprint('main', __name__)

@main.route('/')
def index():
    return render_template('index.html')

@main.route('/health')
def health():
    return jsonify({'status': 'healthy', 'message': 'Tour Planner API is running'}), 200
