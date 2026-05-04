import re
from flask import Blueprint, jsonify, request, current_app, session, render_template
from flask_login import current_user, login_required, login_user, logout_user
from werkzeug.security import check_password_hash, generate_password_hash
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired

from models import Admin, Opportunity, db

routes = Blueprint('routes', __name__)

ALLOWED_CATEGORIES = [
    'Engineering',
    'Design',
    'Marketing',
    'Business',
    'Research',
    'Technology',
    'Education',
    'Other',
]

EMAIL_REGEX = re.compile(r'^[^@\s]+@[^@\s]+\.[^@\s]+$')


def get_request_data():
    if request.is_json:
        return request.get_json(silent=True) or {}
    return request.form.to_dict() if request.form else request.args.to_dict()


def make_serializer():
    return URLSafeTimedSerializer(current_app.config['SECRET_KEY'])


@routes.route('/')
def index_page():
    return render_template('index.html')


@routes.route('/login.html')
def login_page():
    return render_template('login.html')


@routes.route('/dashboard.html')
def dashboard_page():
    return render_template('dashboard.html')


@routes.route('/signup', methods=['POST'])
def signup():
    data = get_request_data()
    full_name = data.get('full_name') or data.get('fullName') or data.get('name')
    email = data.get('email')
    password = data.get('password')
    confirm_password = data.get('confirm_password') or data.get('confirmPassword')

    if not full_name or not email or not password or not confirm_password:
        return jsonify({'error': 'All fields are required.'}), 400

    if not EMAIL_REGEX.match(email):
        return jsonify({'error': 'Invalid email address.'}), 400

    if password != confirm_password:
        return jsonify({'error': 'Passwords do not match.'}), 400

    if len(password) < 8:
        return jsonify({'error': 'Password must be at least 8 characters.'}), 400

    existing = Admin.query.filter_by(email=email.lower()).first()
    if existing:
        return jsonify({'error': 'Email is already registered.'}), 409

    admin = Admin(
        full_name=full_name.strip(),
        email=email.lower().strip(),
        password_hash=generate_password_hash(password, method='sha256'),
    )
    db.session.add(admin)
    db.session.commit()

    return jsonify({'status': 'success', 'admin': admin.to_dict()}), 201


@routes.route('/login', methods=['POST'])
def login():
    data = get_request_data()
    email = data.get('email')
    password = data.get('password')
    remember = data.get('remember') in [True, 'true', '1', 'on', 'yes']

    if not email or not password:
        return jsonify({'error': 'Email and password are required.'}), 400

    user = Admin.query.filter_by(email=email.lower().strip()).first()
    if not user or not check_password_hash(user.password_hash, password):
        return jsonify({'error': 'Invalid email or password.'}), 401

    login_user(user, remember=remember)
    if remember:
        session.permanent = True

    return jsonify({'status': 'success', 'admin': user.to_dict()}), 200


@routes.route('/logout', methods=['POST'])
@login_required
def logout():
    logout_user()
    return jsonify({'status': 'success', 'message': 'Logged out successfully.'}), 200


@routes.route('/reset-password', methods=['POST'])
def reset_password():
    data = get_request_data()
    email = data.get('email')

    if not email:
        return jsonify({'status': 'success', 'message': 'If that email exists, a reset link will be sent.'}), 200

    user = Admin.query.filter_by(email=email.lower().strip()).first()
    if user:
        serializer = make_serializer()
        token = serializer.dumps({'user_id': user.id})
        reset_url = f"/reset-password/confirm?token={token}"
        current_app.logger.info('Password reset link for %s: %s', email, reset_url)

    return jsonify({'status': 'success', 'message': 'If that email exists, a reset link will be sent.'}), 200


@routes.route('/reset-password/confirm', methods=['POST'])
def reset_password_confirm():
    data = get_request_data()
    token = data.get('token')
    new_password = data.get('new_password') or data.get('password')
    confirm_password = data.get('confirm_password')

    if not token or not new_password or not confirm_password:
        return jsonify({'error': 'Token and new password are required.'}), 400

    if new_password != confirm_password:
        return jsonify({'error': 'Passwords do not match.'}), 400

    if len(new_password) < 8:
        return jsonify({'error': 'Password must be at least 8 characters.'}), 400

    serializer = make_serializer()
    try:
        payload = serializer.loads(token, max_age=3600)
    except SignatureExpired:
        return jsonify({'error': 'Reset token has expired.'}), 400
    except BadSignature:
        return jsonify({'error': 'Invalid reset token.'}), 400

    user = Admin.query.get(payload.get('user_id'))
    if not user:
        return jsonify({'error': 'Invalid reset token.'}), 400

    user.password_hash = generate_password_hash(new_password, method='sha256')
    db.session.commit()

    return jsonify({'status': 'success', 'message': 'Password updated successfully.'}), 200


@routes.route('/api/opportunities', methods=['GET'])
@login_required
def get_opportunities():
    opportunities = Opportunity.query.filter_by(admin_id=current_user.id).all()
    return jsonify({'status': 'success', 'data': [opp.to_dict() for opp in opportunities]}), 200


@routes.route('/api/opportunities', methods=['POST'])
@login_required
def create_opportunity():
    data = get_request_data()
    name = data.get('name')
    duration = data.get('duration')
    start_date = data.get('start_date')
    description = data.get('description')
    skills = data.get('skills')
    category = data.get('category')
    future_opportunities = data.get('future_opportunities')
    max_applicants = data.get('max_applicants')

    required = [name, duration, start_date, description, skills, category, future_opportunities, max_applicants]
    if any(field is None or str(field).strip() == '' for field in required):
        return jsonify({'error': 'All opportunity fields are required.'}), 400

    if category not in ALLOWED_CATEGORIES:
        return jsonify({'error': f'Category must be one of: {", ".join(ALLOWED_CATEGORIES)}.'}), 400

    try:
        max_applicants = int(max_applicants)
    except (TypeError, ValueError):
        return jsonify({'error': 'Max applicants must be a valid integer.'}), 400

    opportunity = Opportunity(
        name=name.strip(),
        duration=duration.strip(),
        start_date=start_date.strip(),
        description=description.strip(),
        skills=skills.strip(),
        category=category.strip(),
        future_opportunities=future_opportunities.strip(),
        max_applicants=max_applicants,
        admin_id=current_user.id,
    )

    db.session.add(opportunity)
    db.session.commit()

    return jsonify({'status': 'success', 'data': opportunity.to_dict()}), 201


def get_opportunity_or_404(opportunity_id):
    opportunity = Opportunity.query.get(opportunity_id)
    if not opportunity or opportunity.admin_id != current_user.id:
        return None
    return opportunity


@routes.route('/api/opportunities/<int:opportunity_id>', methods=['GET'])
@login_required
def get_opportunity(opportunity_id):
    opportunity = get_opportunity_or_404(opportunity_id)
    if not opportunity:
        return jsonify({'error': 'Opportunity not found.'}), 404
    return jsonify({'status': 'success', 'data': opportunity.to_dict()}), 200


@routes.route('/api/opportunities/<int:opportunity_id>/edit', methods=['PUT', 'POST'])
@login_required
def edit_opportunity(opportunity_id):
    opportunity = get_opportunity_or_404(opportunity_id)
    if not opportunity:
        return jsonify({'error': 'Opportunity not found.'}), 404

    data = get_request_data()
    name = data.get('name')
    duration = data.get('duration')
    start_date = data.get('start_date')
    description = data.get('description')
    skills = data.get('skills')
    category = data.get('category')
    future_opportunities = data.get('future_opportunities')
    max_applicants = data.get('max_applicants')

    if category and category not in ALLOWED_CATEGORIES:
        return jsonify({'error': f'Category must be one of: {", ".join(ALLOWED_CATEGORIES)}.'}), 400

    if name:
        opportunity.name = name.strip()
    if duration:
        opportunity.duration = duration.strip()
    if start_date:
        opportunity.start_date = start_date.strip()
    if description:
        opportunity.description = description.strip()
    if skills:
        opportunity.skills = skills.strip()
    if category:
        opportunity.category = category.strip()
    if future_opportunities:
        opportunity.future_opportunities = future_opportunities.strip()
    if max_applicants is not None:
        try:
            opportunity.max_applicants = int(max_applicants)
        except (TypeError, ValueError):
            return jsonify({'error': 'Max applicants must be a valid integer.'}), 400

    db.session.commit()
    return jsonify({'status': 'success', 'data': opportunity.to_dict()}), 200


@routes.route('/api/opportunities/<int:opportunity_id>', methods=['DELETE'])
@login_required
def delete_opportunity(opportunity_id):
    opportunity = get_opportunity_or_404(opportunity_id)
    if not opportunity:
        return jsonify({'error': 'Opportunity not found.'}), 404

    db.session.delete(opportunity)
    db.session.commit()
    return jsonify({'status': 'success', 'message': 'Opportunity deleted.'}), 200
