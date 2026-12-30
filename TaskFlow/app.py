import os, sqlite3
from functools import wraps
from flask import Flask, g, jsonify, render_template, request, session
from werkzeug.security import generate_password_hash, check_password_hash
app=Flask(__name__); app.secret_key=os.environ.get('SECRET_KEY','change-this-secret-before-deploy'); DB=os.environ.get('DATABASE_PATH','taskflow.db')
def conn():
 if 'db' not in g: g.db=sqlite3.connect(DB); g.db.row_factory=sqlite3.Row; g.db.execute('PRAGMA foreign_keys=ON')
 return g.db
@app.teardown_appcontext
def close(_):
 d=g.pop('db',None)
 if d: d.close()
def init():
 d=sqlite3.connect(DB); d.executescript('''CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY,name TEXT NOT NULL,email TEXT UNIQUE NOT NULL COLLATE NOCASE,password_hash TEXT NOT NULL); CREATE TABLE IF NOT EXISTS tasks(id INTEGER PRIMARY KEY,user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,title TEXT NOT NULL,description TEXT DEFAULT '',deadline TEXT,priority TEXT NOT NULL CHECK(priority IN ('Low','Medium','High')),status TEXT NOT NULL CHECK(status IN ('Pending','In Progress','Completed')),created_at TEXT DEFAULT CURRENT_TIMESTAMP); CREATE INDEX IF NOT EXISTS idx_tasks_user ON tasks(user_id);'''); d.commit(); d.close()
def user():
 uid=session.get('uid'); return conn().execute('SELECT id,name,email FROM users WHERE id=?',(uid,)).fetchone() if uid else None
def auth(fn):
 @wraps(fn)
 def wrapped(*a,**k):
  if not user(): return jsonify(error='Please log in first.'),401
  return fn(*a,**k)
 return wrapped
def clean(data,partial=False):
 if not isinstance(data,dict): return None,'Invalid request body.'
 allowed={'title','description','deadline','priority','status'}
 if set(data)-allowed:return None,'Unexpected fields in request.'
 out={}
 for key,default in [('title',''),('description',''),('deadline',''),('priority','Medium'),('status','Pending')]:
  if partial and key not in data:continue
  val=data.get(key,default)
  if key=='title':
   val=str(val or '').strip()
   if not val or len(val)>120:return None,'Title is required (maximum 120 characters).'
  elif key=='description':
   val=str(val or '').strip()
   if len(val)>1000:return None,'Description is too long.'
  elif key=='deadline':
   val=str(val or '').strip() or None
   if val:
    import datetime
    try: datetime.date.fromisoformat(val)
    except ValueError:return None,'Invalid deadline date.'
  elif key=='priority' and val not in ('Low','Medium','High'):return None,'Invalid priority.'
  elif key=='status' and val not in ('Pending','In Progress','Completed'):return None,'Invalid status.'
  out[key]=val
 return out,None
def obj(r):return {k:r[k] for k in ('id','title','description','deadline','priority','status','created_at')}
@app.get('/')
def home():return render_template('index.html')
@app.get('/health')
def health():return jsonify(status='ok')
@app.get('/api/me')
def me():
 u=user();return jsonify(user=dict(u) if u else None)
@app.post('/api/register')
def register():
 x=request.get_json(silent=True) or {}; name=str(x.get('name','')).strip(); email=str(x.get('email','')).strip().lower(); pw=x.get('password','')
 if len(name)<2:return jsonify(error='Name must contain at least 2 characters.'),400
 if '@' not in email or '.' not in email.split('@')[-1]:return jsonify(error='Enter a valid email address.'),400
 if len(pw)<8:return jsonify(error='Password must be at least 8 characters.'),400
 try:
  c=conn().execute('INSERT INTO users(name,email,password_hash) VALUES(?,?,?)',(name,email,generate_password_hash(pw)));conn().commit()
 except sqlite3.IntegrityError:return jsonify(error='An account with this email already exists.'),409
 session.clear();session['uid']=c.lastrowid;return jsonify(user={'id':c.lastrowid,'name':name,'email':email}),201
@app.post('/api/login')
def login():
 x=request.get_json(silent=True) or {};r=conn().execute('SELECT * FROM users WHERE email=?',(str(x.get('email','')).strip().lower(),)).fetchone()
 if not r or not check_password_hash(r['password_hash'],x.get('password','')):return jsonify(error='Incorrect email or password.'),401
 session.clear();session['uid']=r['id'];return jsonify(user={'id':r['id'],'name':r['name'],'email':r['email']})
@app.post('/api/logout')
def logout():session.clear();return jsonify(ok=True)
@app.get('/api/tasks')
@auth
def tasks():
 rows=conn().execute("SELECT * FROM tasks WHERE user_id=? ORDER BY id DESC",(user()['id'],)).fetchall();return jsonify(tasks=[obj(r) for r in rows])
@app.post('/api/tasks')
@auth
def create():
 x,e=clean(request.get_json(silent=True) or {})
 if e:return jsonify(error=e),400
 c=conn().execute('INSERT INTO tasks(user_id,title,description,deadline,priority,status) VALUES(?,?,?,?,?,?)',(user()['id'],x['title'],x['description'],x['deadline'],x['priority'],x['status']));conn().commit();r=conn().execute('SELECT * FROM tasks WHERE id=?',(c.lastrowid,)).fetchone();return jsonify(task=obj(r)),201
@app.put('/api/tasks/<int:tid>')
@auth
def update(tid):
 uid=user()['id'];r=conn().execute('SELECT id FROM tasks WHERE id=? AND user_id=?',(tid,uid)).fetchone()
 if not r:return jsonify(error='Task not found.'),404
 x,e=clean(request.get_json(silent=True) or {},True)
 if e:return jsonify(error=e),400
 if not x:return jsonify(error='No fields to update.'),400
 cols=','.join(k+'=?' for k in x);conn().execute(f'UPDATE tasks SET {cols} WHERE id=? AND user_id=?',(*x.values(),tid,uid));conn().commit();r=conn().execute('SELECT * FROM tasks WHERE id=?',(tid,)).fetchone();return jsonify(task=obj(r))
@app.delete('/api/tasks/<int:tid>')
@auth
def delete(tid):
 c=conn().execute('DELETE FROM tasks WHERE id=? AND user_id=?',(tid,user()['id']));conn().commit()
 if not c.rowcount:return jsonify(error='Task not found.'),404
 return jsonify(ok=True)
init()
if __name__=='__main__':app.run(host='0.0.0.0',port=int(os.environ.get('PORT',8000)))
