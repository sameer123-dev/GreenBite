from flask import Flask, render_template, request, redirect, url_for, session, flash, abort, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from datetime import datetime, timedelta
import sqlite3, os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_PATH = os.path.join(BASE_DIR, 'greenbite.db')
app = Flask(__name__)
app.secret_key = os.environ.get('GREENBITE_SECRET', 'change-this-secret-before-deployment')

STATUSES = ('Available', 'Requested', 'Accepted', 'Picked Up', 'Completed', 'Expired')

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys = ON')
    return conn

def init_db():
    db = get_db()
    db.executescript('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL CHECK(role IN ('donor','ngo','admin')),
        organization TEXT DEFAULT '',
        location TEXT DEFAULT '',
        created_at TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS donations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        donor_id INTEGER NOT NULL REFERENCES users(id),
        title TEXT NOT NULL,
        category TEXT NOT NULL,
        quantity REAL NOT NULL CHECK(quantity > 0),
        unit TEXT NOT NULL,
        description TEXT DEFAULT '',
        location TEXT NOT NULL,
        pickup_deadline TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'Available',
        created_at TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS requests (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        donation_id INTEGER NOT NULL REFERENCES donations(id),
        ngo_id INTEGER NOT NULL REFERENCES users(id),
        message TEXT DEFAULT '',
        status TEXT NOT NULL DEFAULT 'Pending',
        created_at TEXT NOT NULL,
        UNIQUE(donation_id, ngo_id)
    );
    ''')
    # Seed demonstration accounts so the prototype can be evaluated immediately.
    demos = [
        ('GreenBite Admin','admin@greenbite.demo','GreenBite123!','admin','Platform Administration','Delhi'),
        ('FreshFork Kitchen','donor@greenbite.demo','GreenBite123!','donor','FreshFork Kitchen','Lajpat Nagar, Delhi'),
        ('Hope Community NGO','ngo@greenbite.demo','GreenBite123!','ngo','Hope Community NGO','South Delhi')
    ]
    for name,email,password,role,org,loc in demos:
        db.execute('INSERT OR IGNORE INTO users(name,email,password_hash,role,organization,location,created_at) VALUES(?,?,?,?,?,?,?)',
                   (name,email,generate_password_hash(password),role,org,loc,datetime.now().isoformat(timespec='minutes')))
    donor = db.execute("SELECT id FROM users WHERE email='donor@greenbite.demo'").fetchone()
    count = db.execute('SELECT COUNT(*) AS n FROM donations').fetchone()['n']
    if count == 0 and donor:
        samples = [
            ('Fresh vegetable boxes','Vegetables',18,'kg','Seasonal vegetables, sorted and packed.','Lajpat Nagar, Delhi',(datetime.now()+timedelta(hours=5)).strftime('%Y-%m-%dT%H:%M')),
            ('Prepared meal packs','Prepared Meals',30,'meals','Freshly prepared vegetarian meals. Kept covered and ready for collection.','Greater Kailash, Delhi',(datetime.now()+timedelta(hours=3)).strftime('%Y-%m-%dT%H:%M')),
            ('Bakery surplus','Bakery',24,'items','Assorted bread rolls and buns from today.','Nehru Place, Delhi',(datetime.now()+timedelta(hours=7)).strftime('%Y-%m-%dT%H:%M'))
        ]
        for s in samples:
            db.execute('''INSERT INTO donations(donor_id,title,category,quantity,unit,description,location,pickup_deadline,status,created_at)
                          VALUES(?,?,?,?,?,?,?,?,?,?)''',(donor['id'],*s,'Available',datetime.now().isoformat(timespec='minutes')))
    db.commit(); db.close()

init_db()

def current_user():
    if 'user_id' not in session: return None
    db=get_db(); user=db.execute('SELECT * FROM users WHERE id=?',(session['user_id'],)).fetchone(); db.close(); return user

def login_required(fn):
    @wraps(fn)
    def wrapped(*args,**kwargs):
        if not current_user():
            flash('Please sign in to continue.','info'); return redirect(url_for('login'))
        return fn(*args,**kwargs)
    return wrapped

def role_required(*roles):
    def decorator(fn):
        @wraps(fn)
        def wrapped(*args,**kwargs):
            user=current_user()
            if not user: return redirect(url_for('login'))
            if user['role'] not in roles: abort(403)
            return fn(*args,**kwargs)
        return wrapped
    return decorator

@app.context_processor
def inject_globals(): return {'user':current_user(), 'now':datetime.now()}

@app.route('/')
def index():
    db=get_db()
    stats=db.execute("SELECT COUNT(*) donations, COALESCE(SUM(quantity),0) quantity, COUNT(DISTINCT donor_id) donors FROM donations WHERE status!='Expired'").fetchone()
    recent=db.execute("SELECT d.*,u.organization FROM donations d JOIN users u ON u.id=d.donor_id WHERE d.status='Available' ORDER BY d.created_at DESC LIMIT 3").fetchall()
    db.close()
    return render_template('index.html',stats=stats,recent=recent)

@app.route('/register',methods=['GET','POST'])
def register():
    if request.method=='POST':
        name=request.form.get('name','').strip(); email=request.form.get('email','').strip().lower(); password=request.form.get('password',''); role=request.form.get('role',''); org=request.form.get('organization','').strip(); location=request.form.get('location','').strip()
        if not name or not email or len(password)<8 or role not in ('donor','ngo'):
            flash('Enter all required details. Password must contain at least 8 characters.','error')
        else:
            db=get_db()
            try:
                cur=db.execute('INSERT INTO users(name,email,password_hash,role,organization,location,created_at) VALUES(?,?,?,?,?,?,?)',(name,email,generate_password_hash(password),role,org,location,datetime.now().isoformat(timespec='minutes')))
                db.commit(); session['user_id']=cur.lastrowid; flash('Your GreenBite account is ready.','success'); db.close(); return redirect(url_for('dashboard'))
            except sqlite3.IntegrityError:
                flash('An account with this email already exists.','error')
            db.close()
    return render_template('register.html')

@app.route('/login',methods=['GET','POST'])
def login():
    if request.method=='POST':
        email=request.form.get('email','').strip().lower(); password=request.form.get('password','')
        db=get_db(); u=db.execute('SELECT * FROM users WHERE email=?',(email,)).fetchone(); db.close()
        if u and check_password_hash(u['password_hash'],password):
            session.clear(); session['user_id']=u['id']; flash('Welcome back, '+u['name']+'.','success'); return redirect(url_for('dashboard'))
        flash('Email or password is incorrect.','error')
    return render_template('login.html')

@app.route('/logout')
def logout(): session.clear(); flash('You have been signed out.','info'); return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    u=current_user(); db=get_db()
    if u['role']=='admin':
        stats=db.execute('''SELECT (SELECT COUNT(*) FROM donations) donations,(SELECT COUNT(*) FROM users WHERE role='ngo') ngos,
                            (SELECT COUNT(*) FROM requests) requests,(SELECT COUNT(*) FROM donations WHERE status='Completed') completed''').fetchone()
        donations=db.execute('SELECT d.*,u.organization AS donor_name FROM donations d JOIN users u ON u.id=d.donor_id ORDER BY d.created_at DESC LIMIT 8').fetchall()
        db.close(); return render_template('dashboard_admin.html',stats=stats,donations=donations)
    if u['role']=='donor':
        donations=db.execute('SELECT d.*, (SELECT COUNT(*) FROM requests r WHERE r.donation_id=d.id) request_count FROM donations d WHERE donor_id=? ORDER BY created_at DESC',(u['id'],)).fetchall()
        stats=db.execute("SELECT COUNT(*) total, SUM(CASE WHEN status='Available' THEN 1 ELSE 0 END) available, SUM(CASE WHEN status='Completed' THEN 1 ELSE 0 END) completed FROM donations WHERE donor_id=?",(u['id'],)).fetchone()
        db.close(); return render_template('dashboard_donor.html',donations=donations,stats=stats)
    available=db.execute("SELECT d.*,u.organization AS donor_name FROM donations d JOIN users u ON u.id=d.donor_id WHERE d.status='Available' ORDER BY d.pickup_deadline ASC").fetchall()
    my_requests=db.execute('''SELECT r.*,d.title,d.quantity,d.unit,d.location,d.pickup_deadline,d.status AS donation_status,u.organization AS donor_name
                              FROM requests r JOIN donations d ON d.id=r.donation_id JOIN users u ON u.id=d.donor_id WHERE r.ngo_id=? ORDER BY r.created_at DESC''',(u['id'],)).fetchall()
    db.close(); return render_template('dashboard_ngo.html',available=available,my_requests=my_requests)

@app.route('/donations/new',methods=['GET','POST'])
@role_required('donor')
def new_donation():
    if request.method=='POST':
        title=request.form.get('title','').strip(); category=request.form.get('category',''); location=request.form.get('location','').strip(); unit=request.form.get('unit',''); desc=request.form.get('description','').strip(); deadline=request.form.get('pickup_deadline','')
        try: quantity=float(request.form.get('quantity','0'))
        except ValueError: quantity=0
        if not title or category not in ('Prepared Meals','Bakery','Fruits','Vegetables','Dairy','Packaged Food','Other') or quantity<=0 or unit not in ('kg','meals','items','boxes') or not location or not deadline:
            flash('Please complete all fields with a valid quantity.','error')
        else:
            db=get_db(); db.execute('INSERT INTO donations(donor_id,title,category,quantity,unit,description,location,pickup_deadline,status,created_at) VALUES(?,?,?,?,?,?,?,?,?,?)',(current_user()['id'],title,category,quantity,unit,desc,location,deadline,'Available',datetime.now().isoformat(timespec='minutes'))); db.commit(); db.close()
            flash('Donation listed successfully. NGOs can now view it.','success'); return redirect(url_for('dashboard'))
    return render_template('donation_form.html')

@app.route('/donations/<int:donation_id>')
@login_required
def donation_detail(donation_id):
    db=get_db(); d=db.execute('SELECT d.*,u.organization AS donor_name,u.name AS contact_name FROM donations d JOIN users u ON u.id=d.donor_id WHERE d.id=?',(donation_id,)).fetchone()
    if not d: db.close(); abort(404)
    reqs=[]
    if current_user()['role']=='donor' and d['donor_id']==current_user()['id']:
        reqs=db.execute('SELECT r.*,u.organization AS ngo_name FROM requests r JOIN users u ON u.id=r.ngo_id WHERE r.donation_id=? ORDER BY r.created_at DESC',(donation_id,)).fetchall()
    existing=db.execute('SELECT id FROM requests WHERE donation_id=? AND ngo_id=?',(donation_id,current_user()['id'])).fetchone() if current_user()['role']=='ngo' else None
    db.close(); return render_template('donation_detail.html',d=d,requests=reqs,existing=existing)

@app.route('/donations/<int:donation_id>/request',methods=['POST'])
@role_required('ngo')
def request_donation(donation_id):
    db=get_db(); d=db.execute('SELECT * FROM donations WHERE id=?',(donation_id,)).fetchone()
    if not d or d['status']!='Available': db.close(); flash('This donation is no longer available.','error'); return redirect(url_for('dashboard'))
    try:
        db.execute('INSERT INTO requests(donation_id,ngo_id,message,status,created_at) VALUES(?,?,?,?,?)',(donation_id,current_user()['id'],request.form.get('message','').strip(),'Pending',datetime.now().isoformat(timespec='minutes')))
        db.commit(); flash('Your collection request has been sent to the donor.','success')
    except sqlite3.IntegrityError: flash('You have already requested this donation.','info')
    db.close(); return redirect(url_for('donation_detail',donation_id=donation_id))

@app.route('/requests/<int:request_id>/<action>',methods=['POST'])
@role_required('donor')
def update_request(request_id,action):
    if action not in ('accept','reject'): abort(400)
    db=get_db(); r=db.execute('SELECT r.*,d.donor_id,d.id AS did FROM requests r JOIN donations d ON d.id=r.donation_id WHERE r.id=?',(request_id,)).fetchone()
    if not r or r['donor_id']!=current_user()['id']: db.close(); abort(403)
    if r['status']!='Pending': db.close(); flash('This request has already been reviewed.','info'); return redirect(url_for('donation_detail',donation_id=r['did']))
    status='Accepted' if action=='accept' else 'Rejected'
    db.execute('UPDATE requests SET status=? WHERE id=?',(status,request_id))
    if action=='accept':
        db.execute("UPDATE donations SET status='Requested' WHERE id=?",(r['did'],))
        db.execute("UPDATE requests SET status='Rejected' WHERE donation_id=? AND id!=? AND status='Pending'",(r['did'],request_id))
    db.commit(); db.close(); flash('Request '+status.lower()+'.','success'); return redirect(url_for('donation_detail',donation_id=r['did']))

@app.route('/donations/<int:donation_id>/status',methods=['POST'])
@role_required('donor')
def update_donation_status(donation_id):
    status=request.form.get('status','')
    allowed=('Picked Up','Completed','Available')
    db=get_db(); d=db.execute('SELECT * FROM donations WHERE id=?',(donation_id,)).fetchone()
    if not d or d['donor_id']!=current_user()['id']: db.close(); abort(403)
    if status not in allowed: db.close(); abort(400)
    if status=='Available' and d['status'] not in ('Requested','Available'): db.close(); flash('This donation cannot be reopened from its current status.','error'); return redirect(url_for('donation_detail',donation_id=donation_id))
    db.execute('UPDATE donations SET status=? WHERE id=?',(status,donation_id))
    if status=='Completed': db.execute("UPDATE requests SET status='Completed' WHERE donation_id=? AND status='Accepted'",(donation_id,))
    db.commit(); db.close(); flash('Donation status updated.','success'); return redirect(url_for('donation_detail',donation_id=donation_id))

@app.route('/admin/users')
@role_required('admin')
def admin_users():
    db=get_db(); users=db.execute('SELECT id,name,email,role,organization,location,created_at FROM users ORDER BY created_at DESC').fetchall(); db.close(); return render_template('admin_users.html',users=users)

@app.route('/health')
def health(): return jsonify({'status':'ok','application':'GreenBite','database':'SQLite'})

@app.errorhandler(403)
def forbidden(e): return render_template('error.html',code=403,message='You do not have permission to view this page.'),403
@app.errorhandler(404)
def not_found(e): return render_template('error.html',code=404,message='The page or donation could not be found.'),404

if __name__=='__main__':
    app.run(debug=True)
