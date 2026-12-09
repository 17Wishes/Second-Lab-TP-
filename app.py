from flask import Flask, request
import sqlite3
import html
app = Flask(__name__)



def init_db():
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute(
        '''CREATE TABLE IF NOT EXISTS users
           (id INTEGER PRIMARY KEY, username TEXT, password TEXT)''')
    cursor.execute("SELECT count(*) FROM users")
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", ('admin', 'supersecret'))
        conn.commit()
    conn.close()

@app.route('/')
def home():
    return "Welcome! <a href='/login'>Login</a> | <a href='/search'>Search</a>"

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        conn = sqlite3.connect('users.db')
        cursor = conn.cursor()

        # ИСПРАВЛЕНО (SQLi): Параметризованный запрос
        query = "SELECT * FROM users WHERE username=? AND password=?"
        print(f"DEBUG: Executing {query} with params")

        try:
            cursor.execute(query, (username, password))
            user = cursor.fetchone()
            conn.close()

            if user:
                return f"Login successful! Welcome, {user[1]}"
            else:
                return "Invalid credentials"
        except Exception as e:
            conn.close()
            return f"Database error: {e}"

    return '''
        <form method="post">
            Username: <input type="text" name="username"><br>
            Password: <input type="password" name="password"><br>
            <input type="submit" value="Login">
        </form>
    '''

@app.route('/search')
def search():
    query = request.args.get('q', '')
    # ИСПРАВЛЕНО (XSS): Экранируем спецсимволы HTML
    safe_query = html.escape(query)
    return f"<h1>Search results for: {safe_query}</h1>"

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)