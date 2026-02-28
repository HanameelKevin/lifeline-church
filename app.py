from flask import Flask, render_template, jsonify, request
from datetime import datetime
import random
import os
import logging
from logging.handlers import RotatingFileHandler

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-key-change-in-production')

# Configure logging
if not os.path.exists('logs'):
    os.mkdir('logs')
file_handler = RotatingFileHandler('logs/lifeline.log', maxBytes=10240, backupCount=10)
file_handler.setFormatter(logging.Formatter(
    '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
))
file_handler.setLevel(logging.INFO)
app.logger.addHandler(file_handler)
app.logger.setLevel(logging.INFO)
app.logger.info('Lifeline Church startup')

# ============================================================
#  DATA: Bible Verses
# ============================================================
BIBLE_VERSES = [
    {
        "text": "For I know the plans I have for you, declares the Lord, plans to prosper you and not to harm you, plans to give you hope and a future.",
        "ref": "Jeremiah 29:11",
        "reflection": "God has a beautiful plan for your life. Trust Him even when the path is unclear."
    },
    {
        "text": "I can do all this through him who gives me strength.",
        "ref": "Philippians 4:13",
        "reflection": "No challenge is too great when you draw your strength from Christ."
    },
    {
        "text": "The Lord is my shepherd, I lack nothing.",
        "ref": "Psalm 23:1",
        "reflection": "In God's care, you are fully provided for — spiritually, emotionally, and physically."
    },
    {
        "text": "Trust in the Lord with all your heart and lean not on your own understanding; in all your ways submit to him, and he will make your paths straight.",
        "ref": "Proverbs 3:5-6",
        "reflection": "Surrender your plans to God and watch Him direct your steps with perfect wisdom."
    },
    {
        "text": "Be strong and courageous. Do not be afraid; do not be discouraged, for the Lord your God will be with you wherever you go.",
        "ref": "Joshua 1:9",
        "reflection": "God's presence is your greatest source of courage. You are never alone."
    },
    {
        "text": "Come to me, all you who are weary and burdened, and I will give you rest.",
        "ref": "Matthew 11:28",
        "reflection": "Jesus invites you to lay down every burden. His rest is real and available today."
    }
]

# ============================================================
#  DATA: Uplifting Messages
# ============================================================
UPLIFTING_MESSAGES = [
    {
        "icon": "🌅",
        "title": "New Beginnings",
        "text": "Every sunrise is God's reminder that He makes all things new. Today is a gift — unwrap it with faith.",
        "author": "— Lifeline Family Church"
    },
    {
        "icon": "💪",
        "title": "You Are Stronger Than You Think",
        "text": "The same God who parted the Red Sea, who raised Lazarus, who conquered the grave — He lives in you. You are not weak.",
        "author": "— Pastor Kevin Murungi"
    },
    {
        "icon": "🙏",
        "title": "The Power of Prayer",
        "text": "Prayer is not a last resort; it is your first line of power. When you pray, heaven moves on your behalf.",
        "author": "— Lifeline Family Church"
    }
]

# Church contact information
CHURCH_INFO = {
    'whatsapp': '254741431911',
    'email': 'thelifelinefamilychurch@gmail.com',
    'phone': '0741 431 911',
    'pastor': 'Pastor Kevin Murungi',
    'address': 'Opposite Warwick Hotel, Nanyuki, Kenya'
}

def get_daily_index(arr):
    """Get index based on current day of year"""
    day_of_year = datetime.now().timetuple().tm_yday
    return day_of_year % len(arr)

def format_date(date):
    """Format date for display"""
    return date.strftime('%A, %B %d, %Y')

@app.route('/')
def index():
    """Render the main page"""
    current_date = datetime.now()
    day_verse_idx = get_daily_index(BIBLE_VERSES)
    day_msg_idx = get_daily_index(UPLIFTING_MESSAGES)
    
    # Get random messages for the grid
    available_msgs = [msg for i, msg in enumerate(UPLIFTING_MESSAGES) if i != day_msg_idx]
    random.shuffle(available_msgs)
    more_messages = available_msgs[:3]
    
    context = {
        'banner_verse': BIBLE_VERSES[day_verse_idx],
        'dev_verse': BIBLE_VERSES[day_verse_idx],
        'dev_message': UPLIFTING_MESSAGES[day_msg_idx],
        'more_messages': more_messages,
        'formatted_date': format_date(current_date),
        'current_year': current_date.year,
        'church_info': CHURCH_INFO
    }
    return render_template('index.html', **context)

@app.route('/api/verse/random')
def random_verse():
    """Get a random verse"""
    verse = random.choice(BIBLE_VERSES)
    return jsonify(verse)

@app.route('/api/message/random')
def random_message():
    """Get a random message"""
    message = random.choice(UPLIFTING_MESSAGES)
    return jsonify(message)

@app.route('/api/messages/more')
def more_messages():
    """Get more random messages"""
    exclude_idx = request.args.get('exclude', default=-1, type=int)
    
    if exclude_idx >= 0:
        available = [msg for i, msg in enumerate(UPLIFTING_MESSAGES) if i != exclude_idx]
    else:
        available = UPLIFTING_MESSAGES.copy()
    
    random.shuffle(available)
    return jsonify(available[:3])

@app.route('/submit-prayer', methods=['POST'])
def submit_prayer():
    """Handle prayer request submission"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        name = data.get('name', '').strip()
        category = data.get('category', '')
        prayer_request = data.get('request', '').strip()
        anonymous = data.get('anonymous', False)
        
        if not prayer_request:
            return jsonify({'error': 'Prayer request is required'}), 400
        
        display_name = 'Anonymous' if anonymous else (name or 'A church member')
        cat_label = f" [{category}]" if category else ""
        
        # Log the prayer request
        app.logger.info(f"Prayer Request{cat_label} from {display_name}: {prayer_request[:50]}...")
        
        return jsonify({
            'success': True,
            'message': 'Prayer request received. God bless you! 🙏'
        })
        
    except Exception as e:
        app.logger.error(f"Prayer request error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/submit-contact', methods=['POST'])
def submit_contact():
    """Handle contact form submission"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        name = data.get('name', '').strip()
        email = data.get('email', '').strip()
        subject = data.get('subject', '').strip()
        message = data.get('message', '').strip()
        
        if not name or not message:
            return jsonify({'error': 'Name and message are required'}), 400
        
        # Log the contact message
        app.logger.info(f"Contact from {name} ({email}): {subject}")
        
        return jsonify({
            'success': True,
            'message': 'Message sent successfully! We\'ll get back to you soon.'
        })
        
    except Exception as e:
        app.logger.error(f"Contact form error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'timestamp': datetime.now().isoformat()})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
