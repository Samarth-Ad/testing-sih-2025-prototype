from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os
import json
from werkzeug.utils import secure_filename
import base64

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = 'dev-secret-key-change-in-production'

# Build absolute database path (always correct regardless of working dir)
db_path = os.path.join(os.path.dirname(__file__), "..", "database", "sports_talent.db")
db_path = os.path.abspath(db_path)
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{db_path}"

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB max file size

# Initialize extensions
db = SQLAlchemy(app)
CORS(app)

# Ensure upload & database directories exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(os.path.dirname(db_path), exist_ok=True)

# Database Models
class Athlete(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    phone = db.Column(db.String(15), nullable=False)
    age = db.Column(db.Integer, nullable=False)
    gender = db.Column(db.String(10), nullable=False)
    state = db.Column(db.String(50), nullable=False)
    district = db.Column(db.String(50), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    assessments = db.relationship('Assessment', backref='athlete', lazy=True)

class Assessment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    athlete_id = db.Column(db.Integer, db.ForeignKey('athlete.id'), nullable=False)
    test_type = db.Column(db.String(50), nullable=False)  # sit_ups, vertical_jump, shuttle_run
    video_path = db.Column(db.String(200))
    result_value = db.Column(db.Float)  # Count for sit-ups, height for jump, time for run
    result_unit = db.Column(db.String(20))  # reps, cm, seconds
    is_verified = db.Column(db.Boolean, default=False)
    verification_score = db.Column(db.Float)  # AI confidence score
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    assessment_metadata = db.Column(db.Text)  # JSON string for additional data  ✅ fixed name

# Create tables
with app.app_context():
    db.create_all()

# Routes
@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy', 'message': 'Sports Talent Assessment API is running'})

@app.route('/api/register', methods=['POST'])
def register_athlete():
    try:
        data = request.json
        
        # Check if athlete already exists
        existing_athlete = Athlete.query.filter_by(email=data['email']).first()
        if existing_athlete:
            return jsonify({'error': 'Athlete with this email already exists'}), 400
        
        # Create new athlete
        athlete = Athlete(
            name=data['name'],
            email=data['email'],
            phone=data['phone'],
            age=data['age'],
            gender=data['gender'],
            state=data['state'],
            district=data['district']
        )
        
        db.session.add(athlete)
        db.session.commit()
        
        return jsonify({
            'message': 'Athlete registered successfully',
            'athlete_id': athlete.id,
            'name': athlete.name
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/upload-video', methods=['POST'])


# Here's the corrected upload_video route:
@app.route('/api/upload-video', methods=['POST'])
def upload_video():
    try:
        athlete_id = request.form.get('athlete_id')
        test_type = request.form.get('test_type')
        
        if 'video' not in request.files:
            return jsonify({'error': 'No video file provided'}), 400
        
        video_file = request.files['video']
        
        if video_file.filename == '':
            return jsonify({'error': 'No video selected'}), 400
        
        # Save video file
        filename = secure_filename(f"{athlete_id}_{test_type}_{datetime.now().strftime('%Y%m%d%H%M%S')}.mp4")
        video_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        video_file.save(video_path)
        
        # Placeholder: AI analysis
        from analyze_video import analyze_performance
        result = analyze_performance(video_path, test_type)
        
        # Create assessment record
        assessment = Assessment(
            athlete_id=athlete_id,
            test_type=test_type,
            video_path=video_path,
            result_value=result.get('value', 0),
            result_unit=result.get('unit', ''),
            is_verified=result.get('is_verified', False),
            verification_score=result.get('confidence', 0),
            assessment_metadata=json.dumps(result.get('metadata', {}))  # ✅ Fixed parameter name
        )
        
        db.session.add(assessment)
        db.session.commit()
        
        return jsonify({
            'message': 'Video uploaded and analyzed successfully',
            'assessment_id': assessment.id,
            'result': result
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/athletes', methods=['GET'])
def get_athletes():
    try:
        athletes = Athlete.query.all()
        athletes_data = []
        
        for athlete in athletes:
            athlete_info = {
                'id': athlete.id,
                'name': athlete.name,
                'email': athlete.email,
                'age': athlete.age,
                'gender': athlete.gender,
                'state': athlete.state,
                'district': athlete.district,
                'registered_date': athlete.created_at.strftime('%Y-%m-%d'),
                'assessments_count': len(athlete.assessments)
            }
            athletes_data.append(athlete_info)
        
        return jsonify({'athletes': athletes_data}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/assessments/<int:athlete_id>', methods=['GET'])
def get_athlete_assessments(athlete_id):
    try:
        assessments = Assessment.query.filter_by(athlete_id=athlete_id).all()
        assessments_data = []
        
        for assessment in assessments:
            assessment_info = {
                'id': assessment.id,
                'test_type': assessment.test_type,
                'result_value': assessment.result_value,
                'result_unit': assessment.result_unit,
                'is_verified': assessment.is_verified,
                'verification_score': assessment.verification_score,
                'date': assessment.created_at.strftime('%Y-%m-%d %H:%M:%S')
            }
            assessments_data.append(assessment_info)
        
        return jsonify({'assessments': assessments_data}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/leaderboard/<test_type>', methods=['GET'])
def get_leaderboard(test_type):
    try:
        assessments = db.session.query(Assessment, Athlete).join(
            Athlete, Assessment.athlete_id == Athlete.id
        ).filter(
            Assessment.test_type == test_type,
            Assessment.is_verified == True
        ).order_by(Assessment.result_value.desc()).limit(10).all()
        
        leaderboard = []
        for assessment, athlete in assessments:
            leaderboard.append({
                'rank': len(leaderboard) + 1,
                'athlete_name': athlete.name,
                'age': athlete.age,
                'gender': athlete.gender,
                'state': athlete.state,
                'result': f"{assessment.result_value} {assessment.result_unit}",
                'date': assessment.created_at.strftime('%Y-%m-%d')
            })
        
        return jsonify({'leaderboard': leaderboard, 'test_type': test_type}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
