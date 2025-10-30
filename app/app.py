from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
import joblib
import pandas as pd
import sqlite3
import os
from pathlib import Path

app = Flask(__name__)
app.secret_key = 'your-very-secret-key-here'  # Change this to a random string in production

# Database setup
def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    if not os.path.exists('database.db'):
        conn = get_db_connection()
        conn.execute('''CREATE TABLE users (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        username TEXT UNIQUE NOT NULL,
                        email TEXT UNIQUE NOT NULL,
                        password TEXT NOT NULL)''')
        conn.commit()
        conn.close()

init_db()

# Load ML models
def load_models():
    try:
        base_dir = Path(__file__).parent
        models_dir = base_dir / "models"
        
        model_path = r'C:\Users\user\OneDrive\Desktop\fake_job_prediction\models\random_forest_model.pkl'
        vectorizer_path = r'C:\Users\user\OneDrive\Desktop\fake_job_prediction\models\tfidf_vectorizer.pkl'
        
        model = joblib.load(model_path)
        vectorizer = joblib.load(vectorizer_path)
        print("✅ Models loaded successfully!")
        return model, vectorizer
    except Exception as e:
        print(f"❌ Error loading models: {e}")
        raise

model, vectorizer = load_models()

# Authentication routes
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        
        conn = get_db_connection()
        try:
            conn.execute(
                "INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
                (username, email, generate_password_hash(password))
            )
            conn.commit()
            flash('Registration successful! Please log in.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Username or email already exists', 'error')
        finally:
            conn.close()
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = get_db_connection()
        user = conn.execute(
            'SELECT * FROM users WHERE username = ?', (username,)
        ).fetchone()
        conn.close()
        
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            flash('Logged in successfully!', 'success')
            return redirect(url_for('home'))
        else:
            flash('Invalid username or password', 'error')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out', 'info')
    return redirect(url_for('home'))

# Main application routes
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/analyze-text', methods=['POST'])
def analyze_text():
    if 'user_id' not in session:
        flash('Please log in to use this feature', 'error')
        return redirect(url_for('login'))
    
    text = request.form.get('description', '')
    if not text:
        return render_template('index.html', error="Please enter job description")
    
    try:
        input_data = pd.Series([text])
        transformed_input = vectorizer.transform(input_data)
        prediction = model.predict(transformed_input)
        result = '❌ Fake Job Posting' if prediction[0] == 1 else '✅ Real Job Posting'
        return render_template('result.html', prediction=result)
    except Exception as e:
        return render_template('index.html', error=f"Analysis error: {str(e)}")

@app.route('/analyze-url', methods=['POST'])
def analyze_url():
    if 'user_id' not in session:
        return jsonify({'error': 'Please log in to use this feature'}), 401
    
    data = request.get_json()
    url = data.get('url', '').strip()
    
    if not url:
        return jsonify({'error': 'URL is required'}), 400
    
    # For demo purposes - replace with actual scraping in production
    sample_text = "This is simulated content from URL. In production, this would be scraped from the webpage."
    
    try:
        input_data = pd.Series([sample_text])
        transformed_input = vectorizer.transform(input_data)
        prediction = model.predict(transformed_input)
        
        return jsonify({
            'prediction': '❌ Fake Job Posting' if prediction[0] == 1 else '✅ Real Job Posting',
            'sample_text': sample_text[:300] + '...' if len(sample_text) > 300 else sample_text
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)