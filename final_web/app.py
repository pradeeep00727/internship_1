from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

# ------------------ DATABASE SETUP ------------------ #
def init_db():
    conn = sqlite3.connect('dineflow.db')
    c = conn.cursor()

    c.execute('''CREATE TABLE IF NOT EXISTS community_dishes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT,
                    mood TEXT,
                    likes INTEGER DEFAULT 0)''')

    c.execute('''CREATE TABLE IF NOT EXISTS comments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    dish_id INTEGER,
                    comment TEXT,
                    FOREIGN KEY(dish_id) REFERENCES community_dishes(id))''')

    # Add sample dishes if empty - but with 0 likes so they don't appear in community initially
    c.execute("SELECT COUNT(*) FROM community_dishes")
    if c.fetchone()[0] == 0:
        dishes = [
            # Happy mood dishes (12 dishes)
            ("Pizza", "happy"),
            ("Ice Cream", "happy"),
            ("Burger", "happy"),
            ("Chocolate Waffle", "happy"),
            ("Rainbow Cake", "happy"),
            ("Strawberry Ice Cream", "happy"),
            ("Cheesy Pasta", "happy"),
            ("Donuts", "happy"),
            ("Pancakes", "happy"),
            ("Smoothie Bowl", "happy"),
            ("Cupcakes", "happy"),
            ("Milkshake", "happy"),
            
            # Sad mood dishes (12 dishes)
            ("Chocolate Cake", "sad"),
            ("Fries", "sad"),
            ("Momos", "sad"),
            ("Mac and Cheese", "sad"),
            ("Chicken Soup", "sad"),
            ("Hot Chocolate", "sad"),
            ("Grilled Cheese", "sad"),
            ("Ramen Noodles", "sad"),
            ("Mashed Potatoes", "sad"),
            ("Warm Cookies", "sad"),
            ("Creamy Pasta", "sad"),
            ("Bread Pudding", "sad"),
            
            # Energetic mood dishes (12 dishes)
            ("Protein Smoothie", "energetic"),
            ("Energy Bars", "energetic"),
            ("Quinoa Bowl", "energetic"),
            ("Acai Bowl", "energetic"),
            ("Green Smoothie", "energetic"),
            ("Granola Parfait", "energetic"),
            ("Avocado Toast", "energetic"),
            ("Protein Wrap", "energetic"),
            ("Fresh Fruit Salad", "energetic"),
            ("Chia Pudding", "energetic"),
            ("Power Salad", "energetic"),
            ("Matcha Latte", "energetic"),
            
            # Relaxed mood dishes (12 dishes)
            ("Herbal Tea", "relaxed"),
            ("Chamomile Cookies", "relaxed"),
            ("Lavender Honey Cake", "relaxed"),
            ("Vanilla Pudding", "relaxed"),
            ("Meditation Bowl", "relaxed"),
            ("Zen Garden Salad", "relaxed"),
            ("Peaceful Pasta", "relaxed"),
            ("Calming Soup", "relaxed"),
            ("Mindful Miso", "relaxed"),
            ("Serenity Smoothie", "relaxed"),
            ("Tranquil Tea Cake", "relaxed"),
            ("Harmony Bowl", "relaxed"),
            
            # Other dishes
            ("Spicy Wings", "angry"),
            ("Chili Paneer", "angry"),
            ("Tacos", "angry"),
            ("Butter Chicken", "favourite"),
            ("Biryani", "favourite"),
            ("Paneer Tikka", "favourite")
        ]
        # Insert with 0 likes initially
        c.executemany("INSERT INTO community_dishes (name, mood, likes) VALUES (?, ?, 0)", dishes)

    conn.commit()
    conn.close()

# ------------------ ROUTES ------------------ #

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/menu')
def menu():
    # Get all dishes for menu display
    conn = sqlite3.connect('dineflow.db')
    c = conn.cursor()
    c.execute("SELECT * FROM community_dishes ORDER BY name")
    dishes = c.fetchall()
    
    c.execute("SELECT * FROM comments")
    comment_data = c.fetchall()
    conn.close()
    
    comments = {}
    for cid, dish_id, text in comment_data:
        comments.setdefault(dish_id, []).append(text)
    
    return render_template('menu.html', dishes=dishes, comments=comments)

@app.route('/reservation', methods=['GET'])
def reservation_page():
    return render_template('reservation.html')

@app.route('/reservation', methods=['POST'])
def handle_reservation():
    name = request.form.get('name')
    email = request.form.get('email')
    phone = request.form.get('phone')
    date = request.form.get('date')
    time = request.form.get('time')
    guests = request.form.get('guests')
    requests_text = request.form.get('requests')

    # Save to DB or log (optional)
    return render_template('reservation_succes.html',
                           name=name, date=date, time=time, guests=guests)

@app.route('/community')
def community_confirm():
    return render_template('community_confirm.html')

@app.route('/community-page')
def community_page():
    conn = sqlite3.connect('dineflow.db')
    c = conn.cursor()

    # Only get dishes that have been liked (likes > 0)
    c.execute("SELECT * FROM community_dishes WHERE likes > 0 ORDER BY likes DESC")
    dishes = c.fetchall()

    c.execute("SELECT * FROM comments")
    comment_data = c.fetchall()
    conn.close()

    comments = {}
    for cid, dish_id, text in comment_data:
        comments.setdefault(dish_id, []).append(text)

    return render_template('community.html', dishes=dishes, comments=comments)

@app.route('/like/<int:dish_id>', methods=['POST'])
def like_dish(dish_id):
    conn = sqlite3.connect('dineflow.db')
    c = conn.cursor()
    c.execute("UPDATE community_dishes SET likes = likes + 1 WHERE id = ?", (dish_id,))
    conn.commit()
    conn.close()
    
    # Get the referring page to redirect back
    referrer = request.referrer
    if referrer and '/mood/' in referrer:
        return redirect(referrer)
    elif referrer and '/menu' in referrer:
        return redirect(referrer)
    return redirect('/community-page')

@app.route('/comment/<int:dish_id>', methods=['POST'])
def add_comment(dish_id):
    comment = request.form.get('comment')
    if comment:
        conn = sqlite3.connect('dineflow.db')
        c = conn.cursor()
        c.execute("INSERT INTO comments (dish_id, comment) VALUES (?, ?)", (dish_id, comment))
        conn.commit()
        conn.close()
    
    # Get the referring page to redirect back
    referrer = request.referrer
    if referrer and '/mood/' in referrer:
        return redirect(referrer)
    elif referrer and '/menu' in referrer:
        return redirect(referrer)
    return redirect('/community-page')

@app.route('/top-dishes')
def top_dishes():
    conn = sqlite3.connect('dineflow.db')
    c = conn.cursor()
    
    # Get all dishes with likes > 0, ordered by likes descending
    c.execute("SELECT * FROM community_dishes WHERE likes > 0 ORDER BY likes DESC")
    dishes = c.fetchall()
    
    # Get all comments
    c.execute("SELECT * FROM comments")
    comment_data = c.fetchall()
    
    # Get statistics
    c.execute("SELECT COUNT(*) FROM community_dishes WHERE likes > 0")
    total_dishes = c.fetchone()[0]
    
    c.execute("SELECT SUM(likes) FROM community_dishes")
    total_likes = c.fetchone()[0] or 0
    
    c.execute("SELECT COUNT(*) FROM comments")
    total_comments = c.fetchone()[0]
    
    conn.close()
    
    # Organize comments by dish_id
    comments = {}
    for cid, dish_id, text in comment_data:
        comments.setdefault(dish_id, []).append(text)
    
    return render_template('top_dishes.html', 
                         dishes=dishes, 
                         comments=comments,
                         total_dishes=total_dishes,
                         total_likes=total_likes,
                         total_comments=total_comments)

@app.route('/offers')
def offers():
    return render_template('offers.html')

# NEW ROUTE FOR MOOD QUIZ
@app.route('/mood-quiz')
def mood_quiz():
    return render_template('moodquizpage.html')

@app.route('/mood/<mood_type>')
def mood_page(mood_type):
    # Get dishes for the specific mood
    conn = sqlite3.connect('dineflow.db')
    c = conn.cursor()
    
    c.execute("SELECT * FROM community_dishes WHERE mood = ?", (mood_type.lower(),))
    dishes = c.fetchall()
    
    c.execute("SELECT * FROM comments")
    comment_data = c.fetchall()
    conn.close()
    
    comments = {}
    for cid, dish_id, text in comment_data:
        comments.setdefault(dish_id, []).append(text)
    
    # Render specific mood template based on mood type
    if mood_type.lower() == 'happy':
        return render_template('happy.html', dishes=dishes, comments=comments)
    elif mood_type.lower() == 'sad':
        return render_template('sad.html', dishes=dishes, comments=comments)
    elif mood_type.lower() == 'energetic':
        return render_template('energetic.html', dishes=dishes, comments=comments)
    elif mood_type.lower() == 'relaxed':
        return render_template('relaxed.html', dishes=dishes, comments=comments)
    else:
        return f"<h1>{mood_type.capitalize()} Mood Page</h1><p>Coming soon...</p><a href='/'>Back to Home</a>"

# ------------------ CLEAR COMMUNITY (OPTIONAL ADMIN ROUTE) ------------------ #
@app.route('/clear-community', methods=['POST'])
def clear_community():
    """Optional route to reset all likes to 0 - useful for testing"""
    conn = sqlite3.connect('dineflow.db')
    c = conn.cursor()
    c.execute("UPDATE community_dishes SET likes = 0")
    c.execute("DELETE FROM comments")  # Also clear comments if needed
    conn.commit()
    conn.close()
    return redirect('/community-page')

# ------------------ START APP ------------------ #
if __name__ == '__main__':
    init_db()
    app.run(debug=True)