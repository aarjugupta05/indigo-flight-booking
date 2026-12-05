from flask import Flask, render_template, request, redirect, url_for, session, send_from_directory, flash
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3, os, uuid

BASE = os.path.abspath(os.path.dirname(__file__))
DB = os.path.join(BASE, 'indigo.db')
UPLOAD = os.path.join(BASE, 'private_uploads')
os.makedirs(UPLOAD, exist_ok=True)
app = Flask(__name__, template_folder='.')
app.secret_key = os.environ.get('SECRET_KEY', 'replace-this-secret-before-deployment')
ADMIN_USER = os.environ.get('ADMIN_USER', 'admin')
ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', 'ChangeMe123!')


def db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con


def init_db():
    with db() as con:
        con.execute('''CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT, pnr TEXT NOT NULL,
            phone TEXT NOT NULL, passenger TEXT NOT NULL, filename TEXT NOT NULL)''')
init_db()
@app.route('/', methods=['GET', 'POST'])
def home():
    if request.method == 'POST':
        pnr = request.form.get('pnr','').strip().upper()
        phone = request.form.get('phone','').strip()
        with db() as con:
            ticket = con.execute('SELECT id, passenger FROM tickets WHERE upper(pnr)=? AND phone=?', (pnr, phone)).fetchone()
        if ticket:
            session['ticket_id'] = ticket['id']
            return redirect(url_for('ticket'))
        flash('No ticket found. Check your PNR and registered mobile number.')
    return render_template('home.html')

@app.route('/ticket')
def ticket():
    ticket_id = session.get('ticket_id')
    if not ticket_id:
        return redirect(url_for('home'))
    with db() as con:
        row = con.execute('SELECT passenger FROM tickets WHERE id=?', (ticket_id,)).fetchone()
    if not row:
        session.pop('ticket_id', None)
        return redirect(url_for('home'))
    return render_template('ticket.html', passenger=row['passenger'])

@app.route('/download')
def download():
    ticket_id = session.get('ticket_id')
    if not ticket_id:
        return redirect(url_for('home'))
    with db() as con:
        row = con.execute('SELECT filename FROM tickets WHERE id=?', (ticket_id,)).fetchone()
    if not row:
        return redirect(url_for('home'))
    return send_from_directory(UPLOAD, row['filename'], as_attachment=True, download_name='Indigo_Ticket.pdf')

@app.route('/admin', methods=['GET', 'POST'])
def admin():
    if not session.get('admin'):
        if request.method == 'POST':
            if request.form.get('username') == ADMIN_USER and request.form.get('password') == ADMIN_PASSWORD:
                session['admin'] = True
                return redirect(url_for('admin'))
            flash('Incorrect admin login.')
        return render_template('admin_login.html')
    if request.method == 'POST':
        file = request.files.get('pdf')
        pnr = request.form.get('pnr','').strip().upper()
        phone = request.form.get('phone','').strip()
        passenger = request.form.get('passenger','').strip()
        if not file or not file.filename.lower().endswith('.pdf') or not pnr or not phone or not passenger:
            flash('Enter all details and choose a PDF file.')
        else:
            filename = uuid.uuid4().hex + '.pdf'
            file.save(os.path.join(UPLOAD, filename))
            with db() as con:
                con.execute('INSERT INTO tickets (pnr, phone, passenger, filename) VALUES (?,?,?,?)', (pnr, phone, passenger, filename))
            flash('Ticket uploaded privately.')
    with db() as con:
        tickets = con.execute('SELECT id, pnr, passenger FROM tickets ORDER BY id DESC').fetchall()
    return render_template('admin.html', tickets=tickets)

@app.route('/admin/logout')
def logout():
    session.pop('admin', None)
    return redirect(url_for('home'))

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)), debug=False)
