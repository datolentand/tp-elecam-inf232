from flask import Flask, render_template, request, redirect
import sqlite3
import os

app = Flask(__name__)

def init_db():
    conn = sqlite3.connect('data.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS inscrits
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  nom TEXT NOT NULL,
                  age INTEGER NOT NULL,
                  quartier TEXT NOT NULL,
                  sexe TEXT NOT NULL,
                  a_vote TEXT NOT NULL)''')
    conn.commit()
    conn.close()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/inscrire', methods=['POST'])
def inscrire():
    nom = request.form['nom']
    age = request.form['age']
    quartier = request.form['quartier']
    sexe = request.form['sexe']
    a_vote = request.form['a_vote']

    conn = sqlite3.connect('data.db')
    c = conn.cursor()
    c.execute("INSERT INTO inscrits (nom, age, quartier, sexe, a_vote) VALUES (?,?,?,?,?)",
              (nom, age, quartier, sexe, a_vote))
    conn.commit()
    conn.close()
    return redirect('/dashboard')

@app.route('/dashboard')
def dashboard():
    conn = sqlite3.connect('data.db')
    c = conn.cursor()

    # Analyse descriptive
    c.execute("SELECT COUNT(*) FROM inscrits")
    total = c.fetchone()[0]

    c.execute("SELECT AVG(age) FROM inscrits")
    moyenne_age = round(c.fetchone()[0] or 0, 1)

    c.execute("SELECT sexe, COUNT(*) FROM inscrits GROUP BY sexe")
    repartition_sexe = dict(c.fetchall())

    c.execute("SELECT a_vote, COUNT(*) FROM inscrits GROUP BY a_vote")
    repartition_vote = dict(c.fetchall())

    c.execute("SELECT quartier, COUNT(*) as nb FROM inscrits GROUP BY quartier ORDER BY nb DESC LIMIT 5")
    top_quartiers = c.fetchall()

    c.execute("SELECT * FROM inscrits ORDER BY id DESC")
    tous_inscrits = c.fetchall()

    conn.close()

    return render_template('dashboard.html',
                           total=total,
                           moyenne_age=moyenne_age,
                           repartition_sexe=repartition_sexe,
                           repartition_vote=repartition_vote,
                           top_quartiers=top_quartiers,
                           inscrits=tous_inscrits)

init_db()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)