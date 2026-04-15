from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "secret123"

def get_db():
    return sqlite3.connect("database.db")

# Create tables
def create_tables():
    conn = get_db()

    conn.execute("""CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT
    )""")

    conn.execute("""CREATE TABLE IF NOT EXISTS books(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        author TEXT,
        price REAL
    )""")

    conn.execute("""CREATE TABLE IF NOT EXISTS cart(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        book_id INTEGER
    )""")

    conn.commit()
    conn.close()

create_tables()

# Home
@app.route('/')
def home():
    db = get_db()
    books = db.execute("SELECT * FROM books").fetchall()
    return render_template("index.html", books=books)

# Register
@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        u = request.form['username']
        p = request.form['password']
        db = get_db()
        db.execute("INSERT INTO users(username,password) VALUES(?,?)",(u,p))
        db.commit()
        return redirect('/login')
    return render_template("register.html")

# Login
@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        u = request.form['username']
        p = request.form['password']
        db = get_db()
        user = db.execute("SELECT * FROM users WHERE username=? AND password=?",(u,p)).fetchone()
        if user:
            session['user_id'] = user[0]
            return redirect('/')
    return render_template("login.html")

# Logout
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

# Add Book (Admin-like)
@app.route('/add', methods=['POST'])
def add_book():
    name = request.form['name']
    author = request.form['author']
    price = request.form['price']
    db = get_db()
    db.execute("INSERT INTO books(name,author,price) VALUES(?,?,?)",(name,author,price))
    db.commit()
    return redirect('/')

# Add to cart
@app.route('/add_to_cart/<int:book_id>')
def add_to_cart(book_id):
    if 'user_id' in session:
        db = get_db()
        db.execute("INSERT INTO cart(user_id,book_id) VALUES(?,?)",
                   (session['user_id'], book_id))
        db.commit()
        return redirect('/cart')
    return redirect('/login')

# View cart
@app.route('/cart')
def cart():
    if 'user_id' not in session:
        return redirect('/login')

    db = get_db()
    items = db.execute("""
    SELECT books.name, books.price 
    FROM cart 
    JOIN books ON cart.book_id = books.id
    WHERE cart.user_id=?
    """,(session['user_id'],)).fetchall()

    return render_template("cart.html", items=items)

# Search
@app.route('/search', methods=['POST'])
def search():
    q = request.form['query']
    db = get_db()
    books = db.execute("SELECT * FROM books WHERE name LIKE ?",('%'+q+'%',)).fetchall()
    return render_template("index.html", books=books)

if __name__ == '__main__':
    app.run(debug=True)