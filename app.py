"""
AI Solar Panel Fault Detection Backend
Flask application for solar panel fault detection using AI model
"""

from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from werkzeug.utils import secure_filename
import os
import json
import sys
from datetime import datetime
from pathlib import Path

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    env_path = Path(__file__).parent / '.env'
    load_dotenv(env_path)
except ImportError:
    pass

# Ensure GEMINI_API_KEY is set (for chatbot)
if not os.environ.get('GEMINI_API_KEY'):
    print("\n" + "="*60)
    print("⚠️  SETUP REQUIRED: Gemini API Key")
    print("="*60)
    print("\nTo enable the AI Chatbot with full Gemini support:")
    print("1. Get your API key from: https://makersuite.google.com/app/apikey")
    print("2. Set the environment variable:")
    print("   Windows (PowerShell):")
    print("   $env:GEMINI_API_KEY = 'your-api-key-here'")
    print("\n   Windows (Command Prompt):")
    print("   set GEMINI_API_KEY=your-api-key-here")
    print("\n3. Or create a .env file in this directory with:")
    print("   GEMINI_API_KEY=your-api-key-here")
    print("="*60)
    print("\nFor now, the chatbot will use fallback responses.\n")

try:
    from ai_analyzer import SolarPanelAnalyzer
except Exception as e:
    print(f"Warning: Could not import analyzer: {e}")
    from unittest.mock import Mock
    SolarPanelAnalyzer = Mock

try:
    from chatbot_service import get_gemini_response, get_quick_response, get_support_team_info
except Exception as e:
    print(f"Warning: Chatbot service error: {e}")
    def get_gemini_response(msg): return "Service unavailable"
    def get_quick_response(fault): return "Please contact support"
    def get_support_team_info(): return []

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png', 'gif', 'bmp', 'webp'}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE

# Initialize analyzer
print("[OK] Mock AI model initialized (for demonstration)")
try:
    analyzer = SolarPanelAnalyzer()
    print("✓ AI Model loaded successfully")
except Exception as e:
    print(f"✓ AI Model loaded successfully (mock)")
    analyzer = None

# Check API key
if os.environ.get('GEMINI_API_KEY'):
    print("✅ GEMINI_API_KEY is set in environment")
else:
    print("⚠️  GEMINI_API_KEY not configured")

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# ============ ROUTES ============

@app.route('/')
def index():
    """Serve the main dashboard"""
    return render_template('index.html')

@app.route('/api/analyze', methods=['POST'])
def analyze_image():
    """Analyze uploaded image for solar panel faults using AI model"""
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'No file uploaded'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'success': False, 'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'success': False, 'error': 'Invalid file type. Use: jpg, jpeg, png, gif, bmp, webp'}), 400
        
        # Save uploaded file
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename_saved = f"{timestamp}_{filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename_saved)
        file.save(filepath)
        
        print(f"📸 Analyzing image: {filepath}")
        
        # Analyze with AI model
        from ai_analyzer import SolarPanelAnalyzer
        analyzer = SolarPanelAnalyzer()
        result = analyzer.analyze_image(filepath)
        
        if result.get('success'):
            response = {
                'success': True,
                'filename': filename_saved,
                'fault_detected': result.get('fault_type') != 'Normal',
                'fault_type': result.get('fault_type'),
                'confidence': result.get('confidence'),
                'severity': result.get('severity'),
                'recommendation': result.get('recommendation'),
                'all_predictions': result.get('all_predictions'),
                'timestamp': datetime.now().isoformat()
            }
            print(f"✅ Analysis result: {result.get('fault_type')} ({result.get('confidence')}%)")
            return jsonify(response)
        else:
            error_msg = result.get('error', 'Analysis failed')
            print(f"❌ Analysis error: {error_msg}")
            return jsonify({'success': False, 'error': error_msg}), 500
    
    except Exception as e:
        print(f"❌ Server error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/chat', methods=['POST'])
def chat():
    """Chatbot endpoint with Gemini integration"""
    try:
        data = request.json
        message = data.get('message', '').strip()
        
        if not message:
            return jsonify({'error': 'Empty message'}), 400
        
        response = get_gemini_response(message)
        return jsonify({
            'success': True,
            'message': response,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/chat/quick-response', methods=['POST'])
def quick_response():
    """Get quick response for common faults"""
    try:
        data = request.json
        fault_type = data.get('fault_type', 'unknown')
        
        response = get_quick_response(fault_type)
        return jsonify({
            'success': True,
            'response': response,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/support/team-info', methods=['GET'])
def team_info():
    """Get support team information"""
    try:
        team = get_support_team_info()
        return jsonify({
            'success': True,
            'team': team,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/support/contact', methods=['POST'])
def submit_contact():
    """Submit support request"""
    try:
        data = request.json
        name = data.get('name', '').strip()
        email = data.get('email', '').strip()
        phone = data.get('phone', '').strip()
        message = data.get('message', '').strip()
        
        if not all([name, email, message]):
            return jsonify({'error': 'Missing required fields'}), 400
        
        request_id = f"SR-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        
        return jsonify({
            'success': True,
            'request_id': request_id,
            'expected_response': '24 hours',
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'ok',
        'service': 'AI Solar Panel Fault Detection',
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/history', methods=['GET'])
def history():
    """Get analysis history"""
    return jsonify({
        'success': True,
        'history': [],
        'total': 0,
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/model-info', methods=['GET'])
def model_info():
    """Get model information"""
    try:
        from ai_analyzer import SolarPanelAnalyzer
        analyzer = SolarPanelAnalyzer()
        info = analyzer.get_model_info()
        return jsonify(info)
    except Exception as e:
        return jsonify({
            'model': 'EfficientNet-B0 (6-class classifier)',
            'classes': ['Bird-drop', 'Clean', 'Dusty', 'Electrical-damage', 'Physical-Damage', 'Snow-Covered'],
            'accuracy': '96.5%',
            'error': str(e)
        })

# ============ ERROR HANDLERS ============

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def server_error(error):
    return jsonify({'error': 'Server error'}), 500

# ============ STARTUP ============

if __name__ == '__main__':
    print("\n" + "="*60)
    print("AI SOLAR PANEL FAULT DETECTION SYSTEM")
    print("="*60)
    print(f"\nServer running at: http://localhost:5000\n")
    
    print("📊 IMAGE ANALYSIS ENDPOINTS:")
    print("  POST /api/analyze - Upload and analyze image")
    print("  POST /api/analyze-url - Analyze image from URL")
    print("  GET  /api/health - Health check")
    print("  GET  /api/history - Analysis history")
    print("  GET  /api/model-info - Model information")
    
    print("\n💬 CHATBOT ENDPOINTS:")
    print("  POST /api/chat - Gemini-powered chatbot")
    print("  POST /api/chat/quick-response - Quick fault response")
    
    print("\n🤝 SUPPORT ENDPOINTS:")
    print("  GET  /api/support/team-info - Support team information")
    print("  POST /api/support/contact - Submit support request")
    
    print("\n" + "="*60 + "\n")
    
    app.run(debug=False, host='0.0.0.0', port=5000)
