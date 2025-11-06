import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, g

# --- App Setup ---
app = Flask(__name__)
DATABASE = 'database.db'
app.config['SECRET_KEY'] = 'a-very-secret-key' 

# --- Database Helper Functions ---
def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row 
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

def init_db():
    """Initializes the database with the required tables."""
    with app.app_context():
        db = get_db()
        with app.open_resource('schema.sql', mode='r') as f:
            db.cursor().executescript(f.read())
        db.commit()
    print("Database initialized.")

@app.route('/', methods=['GET', 'POST'])
def index():
    db = get_db()
    
    # Handle adding a new poll
    if request.method == 'POST':
        question = request.form['question']
        # Options are split by comma
        options = [opt.strip() for opt in request.form['options'].split(',')]
        
        if question and options:
            # Add question to the database
            cur = db.cursor()
            cur.execute("INSERT INTO polls (question) VALUES (?)", (question,))
            poll_id = cur.lastrowid
            
            # Add options to the database
            for option in options:
                cur.execute("INSERT INTO options (poll_id, text) VALUES (?, ?)", (poll_id, option))
            db.commit()
        return redirect(url_for('index'))

    # Fetch all polls and their options to display
    polls_cursor = db.execute("SELECT p.id, p.question, o.id as option_id, o.text, o.votes FROM polls p JOIN options o ON p.id = o.poll_id ORDER BY p.id DESC")
    polls_raw = polls_cursor.fetchall()
    
    # Process data for easier templating
    polls = {}
    for row in polls_raw:
        if row['id'] not in polls:
            polls[row['id']] = {
                'id': row['id'],
                'question': row['question'],
                'options': []
            }
        polls[row['id']]['options'].append({
            'id': row['option_id'],
            'text': row['text'],
            'votes': row['votes']
        })
    
    # Calculate total votes for each poll
    polls_list = []
    for poll in polls.values():
        total_votes = sum(option['votes'] for option in poll['options'])
        poll['total_votes'] = total_votes
        polls_list.append(poll)

    return render_template('index.html', polls=polls_list)

@app.route('/vote/<int:option_id>')
def vote(option_id):
    db = get_db()
    # Increment the vote count for the selected option
    db.execute("UPDATE options SET votes = votes + 1 WHERE id = ?", (option_id,))
    db.commit()
    return redirect(url_for('index'))

@app.route('/poll/<int:poll_id>/delete', methods=['POST'])
def delete_poll(poll_id):
    db = get_db()
    cur = db.cursor()
    # Delete options first due to foreign key relationship
    cur.execute("DELETE FROM options WHERE poll_id = ?", (poll_id,))
    cur.execute("DELETE FROM polls WHERE id = ?", (poll_id,))
    db.commit()
    return redirect(url_for('index'))

# --- Main execution ---
if __name__ == '__main__':
    # Create the database if it doesn't exist
    if not os.path.exists(DATABASE):
        init_db()
    app.run(host='0.0.0.0', port=5000, debug=True)