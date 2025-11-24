"""
Chatbot Service with Gemini API Integration
Handles AI-powered responses and support team management
"""

import os
import json
from datetime import datetime
from pathlib import Path

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    env_path = Path(__file__).parent / '.env'
    load_dotenv(env_path)
except ImportError:
    pass

# Try to import Gemini API
try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False
    print("⚠️  google-generativeai not installed. Install with: pip install google-generativeai")

# Support team data
SUPPORT_TEAM = [
    {
        'id': 1,
        'name': 'Priyanshu Sharma',
        'role': 'Lead Engineer',
        'email': 'priyanshu@solartech.com',
        'phone': '+91-9876543210',
        'availability': 'Monday-Friday, 9AM-6PM IST',
        'expertise': ['Model Training', 'System Architecture']
    },
    {
        'id': 2,
        'name': 'Solar Support Team',
        'role': 'Technical Support',
        'email': 'support@solartech.com',
        'phone': '+91-8765432109',
        'availability': '24/7',
        'expertise': ['Troubleshooting', 'Panel Maintenance']
    },
    {
        'id': 3,
        'name': 'AI Research Team',
        'role': 'Model Optimization',
        'email': 'ai-research@solartech.com',
        'phone': '+91-7654321098',
        'availability': 'Monday-Friday, 10AM-5PM IST',
        'expertise': ['AI/ML', 'Computer Vision']
    }
]

# Fault-specific quick responses
FAULT_RESPONSES = {
    'Snow-Covered': 'Your solar panel appears to be snow-covered. Clean the panel surface carefully using a soft brush or squeegee. Avoid scratching the panel surface.',
    'Cracked': 'A crack has been detected on your panel. Please contact a technician immediately for assessment and potential replacement.',
    'Dirty': 'Your panel surface is dirty. Clean with deionized water and a microfiber cloth. Avoid harsh chemicals.',
    'Bird-Droppings': 'Bird droppings detected. Clean the panel with mild soap and water. Consider installing bird deterrents.',
    'Hot-Spot': 'A hot spot has been detected indicating potential internal damage. Please contact support immediately.',
    'Normal': 'Your solar panel appears to be in good condition. Keep monitoring regularly.'
}

def initialize_gemini():
    """Initialize Gemini API with the API key from environment"""
    try:
        api_key = os.environ.get('GEMINI_API_KEY')
        if not api_key:
            print("⚠️  GEMINI_API_KEY not found in environment variables")
            return False
        
        genai.configure(api_key=api_key)
        print("✅ Gemini API initialized successfully")
        return True
    except Exception as e:
        print(f"⚠️  Failed to initialize Gemini API: {e}")
        return False

def get_gemini_response(user_message: str) -> str:
    """
    Get response from Gemini API with context about solar panels
    Falls back to predefined responses if API unavailable
    """
    
    # System context for the chatbot
    system_context = """You are an expert AI assistant for solar panel fault detection and maintenance.
    You have knowledge about:
    - Solar panel types and specifications
    - Common faults: Snow-Covered, Dusty, Clean, Electrical-damage, Physical-Damage, Bird-drop
    - Maintenance best practices
    - Troubleshooting and repair procedures
    - AI-powered fault detection systems
    
    Provide helpful, accurate, and concise responses about solar panel issues.
    Always prioritize safety and recommend professional help when needed.
    Keep responses clear and easy to understand."""
    
    try:
        if not GEMINI_AVAILABLE:
            return generate_fallback_response(user_message)
        
        api_key = os.environ.get('GEMINI_API_KEY')
        if not api_key:
            return generate_fallback_response(user_message)
        
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-2.5-flash')
        
        prompt = f"{system_context}\n\nUser question: {user_message}\n\nProvide a helpful response:"
        response = model.generate_content(
            prompt,
            generation_config=genai.types.GenerationConfig(
                temperature=0.7,
                max_output_tokens=500
            )
        )
        
        return response.text if response else "Unable to generate response"
    
    except Exception as e:
        print(f"⚠️ Gemini API error: {e}")
        return generate_fallback_response(user_message)

def generate_fallback_response(user_message: str) -> str:
    """Generate fallback response when Gemini API is unavailable"""
    message = user_message.lower()
    
    # Knowledge base for fallback responses
    if any(word in message for word in ['fault', 'faults', 'types', 'categories']):
        return """Our AI system can detect 6 types of solar panel faults:

1. **Clean** - Panel is functioning normally with no issues
2. **Dusty** - Panel surface has dust/dirt accumulation reducing efficiency
3. **Bird-drop** - Bird droppings on panel surface
4. **Snow-Covered** - Panel covered with snow/ice
5. **Electrical-damage** - Internal electrical faults or short circuits
6. **Physical-Damage** - Cracks, breaks, or physical deterioration

Each fault requires different maintenance approaches. Use our AI analyzer to identify the specific issue."""
    
    elif any(word in message for word in ['maintain', 'maintenance', 'care', 'clean']):
        return """Here are best practices for solar panel maintenance:

**Regular Cleaning:**
- Use deionized water and soft cloths
- Avoid harsh chemicals that damage coatings
- Clean during cooler parts of the day
- Check quarterly or after storms

**Visual Inspection:**
- Look for cracks, discoloration, or physical damage
- Monitor for bird droppings or leaf debris
- Check electrical connections for corrosion

**Snow/Ice:**
- Use soft brushes or squeegees gently
- Never use sharp tools that scratch panels
- Remove snow promptly to restore efficiency

**Professional Help:**
- Schedule annual professional inspections
- Contact technicians for electrical issues
- Replace damaged panels promptly"""
    
    elif any(word in message for word in ['snow', 'ice', 'cold']):
        return """**Managing Snow-Covered Panels:**

1. **Removal Method:**
   - Use a soft brush or squeegee
   - Never use metal tools or high pressure
   - Work gently to avoid scratching

2. **Timing:**
   - Remove after heavy snow falls
   - Work during warmer parts of day if possible
   - Be careful of ice underneath

3. **Safety:**
   - Wear appropriate safety gear
   - Don't climb on panels
   - Consider professional removal for hard-to-reach panels

4. **Prevention:**
   - Some areas have snow guards available
   - Proper panel angle helps natural melting
   - Mount panels at steeper angles in snowy climates

Regular snow management can restore up to 80% of panel efficiency."""
    
    elif any(word in message for word in ['bird', 'dropping', 'poop', 'droppings']):
        return """**Handling Bird Droppings:**

1. **Safe Cleaning:**
   - Use soft cloth and mild soap solution
   - Avoid harsh chemicals
   - Rinse thoroughly with deionized water

2. **Prevention:**
   - Install bird deterrents (spikes, nets)
   - Use ultrasonic bird repellents
   - Install mesh guards under panels

3. **When to Call Professional:**
   - If droppings have damaged the coating
   - For large infestations
   - If you can't safely access the panels

4. **Impact:**
   - Bird droppings can reduce efficiency by 10-25%
   - Regular cleaning is essential
   - Check for damage after removal

Prevention is better than frequent cleaning!"""
    
    elif any(word in message for word in ['dusty', 'dust', 'dirt', 'dirty']):
        return """**Cleaning Dusty/Dirty Panels:**

1. **Best Practices:**
   - Use deionized water (prevents mineral deposits)
   - Soft microfiber cloths only
   - Avoid abrasive materials
   - Work early morning or late evening

2. **How Often:**
   - Quarterly in dusty/sandy areas
   - Semi-annual in normal conditions
   - After storms or strong winds

3. **Impact of Dust:**
   - Can reduce efficiency by 5-20%
   - Dust accumulates more in dry climates
   - Regular cleaning improves output significantly

4. **What to Avoid:**
   - Harsh chemicals or detergents
   - High-pressure washers (can damage seals)
   - Cleaning in direct sunlight"""
    
    elif any(word in message for word in ['physical', 'damage', 'crack', 'broken']):
        return """**Dealing with Physical Damage:**

1. **Inspection Signs:**
   - Visible cracks in glass
   - Delamination (layers separating)
   - Discolored patches
   - Moisture inside the panel

2. **Impact:**
   - Even small cracks reduce efficiency
   - Water intrusion can cause short circuits
   - Damaged panels are safety hazards

3. **Solutions:**
   - **Minor damage**: Monitor and use insurance
   - **Major damage**: Professional replacement needed
   - **Safety risk**: Disconnect immediately

4. **Prevention:**
   - Secure panels properly during installation
   - Regular inspections catch problems early
   - Protective covers for harsh weather

**Contact a professional for assessment and replacement.**"""
    
    else:
        return """I'm your AI Solar Panel Assistant powered by Gemini. I can help you with:

• **Fault Detection** - Learn about the 6 types of panel faults
• **Maintenance** - Best practices for panel care
• **Troubleshooting** - Solutions for common issues
• **Cleaning** - How to safely clean your panels
• **Support** - Connect with our expert team

Try asking about a specific fault type or maintenance question!

For immediate support, click "View Support Team" to connect with an expert."""

def get_quick_response(fault_type: str) -> str:
    """
    Get quick response for specific fault types
    """
    fault_type = fault_type.strip().title()
    
    if fault_type in FAULT_RESPONSES:
        return FAULT_RESPONSES[fault_type]
    else:
        return "Please describe the issue in more detail or contact support for assistance."

def get_support_team_info() -> list:
    """
    Get information about the support team
    """
    return SUPPORT_TEAM

def log_chat_message(user_id: str, message: str, response: str, fault_type: str = None):
    """
    Log chat messages for analytics and support
    """
    try:
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'user_id': user_id,
            'message': message,
            'response': response,
            'fault_type': fault_type,
            'session_id': os.environ.get('SESSION_ID', 'unknown')
        }
        
        # Log to file
        log_file = 'chat_logs.json'
        logs = []
        
        if os.path.exists(log_file):
            with open(log_file, 'r') as f:
                logs = json.load(f)
        
        logs.append(log_entry)
        
        with open(log_file, 'w') as f:
            json.dump(logs, f, indent=2)
    
    except Exception as e:
        print(f"Error logging chat: {e}")

def validate_email(email: str) -> bool:
    """Validate email format"""
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_phone(phone: str) -> bool:
    """Validate phone number format"""
    import re
    # Simple validation: at least 10 digits
    digits = re.sub(r'\D', '', phone)
    return len(digits) >= 10

# Initialize Gemini on import
if GEMINI_AVAILABLE:
    initialize_gemini()
