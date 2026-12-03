from flask import Flask, request, jsonify, g, render_template
import sqlite3, os, hashlib, re, json, uuid
from datetime import datetime, timezone
from pathlib import Path

def create_app(test_config=None):
    app = Flask(__name__, template_folder=str(Path(__file__).resolve().parent / "templates"))
    app.config.update(
        AI_ENABLED=os.environ.get("CASEFLOW_AI_ENABLED") == "1",
        DATABASE=os.environ.get("CASEFLOW_DB", "caseflow.sqlite3"),
        UPLOAD_DIR=os.environ.get("CASEFLOW_UPLOAD_DIR", "uploads"),
    )
    if test_config:
        app.config.update(test_config)

    Path(app.config["UPLOAD_DIR"]).mkdir(parents=True, exist_ok=True)

    def db():
        if "db" not in g:
            g.db = sqlite3.connect(app.config["DATABASE"])
            g.db.row_factory = sqlite3.Row
            g.db.execute("PRAGMA foreign_keys=ON")
        return g.db
    @app.teardown_appcontext
    def close(e):
        conn=g.pop('db',None)
        if conn: conn.close()
    def init():
        db().executescript('''CREATE TABLE IF NOT EXISTS matters(id TEXT PRIMARY KEY, client TEXT NOT NULL, contact TEXT, channel TEXT, incident_date TEXT, incident_type TEXT, account TEXT, insurer TEXT, owner TEXT NOT NULL, revision INTEGER DEFAULT 0, created TEXT);
        CREATE TABLE IF NOT EXISTS sources(id TEXT PRIMARY KEY,matter_id TEXT NOT NULL,filename TEXT,kind TEXT,sha256 TEXT,version INTEGER,source_text TEXT,created TEXT,FOREIGN KEY(matter_id) REFERENCES matters(id));
        CREATE TABLE IF NOT EXISTS candidates(id TEXT PRIMARY KEY,matter_id TEXT,source_id TEXT,field TEXT,value TEXT,span TEXT,status TEXT DEFAULT 'Unreviewed',reviewer TEXT,FOREIGN KEY(source_id) REFERENCES sources(id));
        CREATE TABLE IF NOT EXISTS tasks(id TEXT PRIMARY KEY,matter_id TEXT,title TEXT,owner TEXT,due TEXT,status TEXT,source_id TEXT);
        CREATE TABLE IF NOT EXISTS alerts(id TEXT PRIMARY KEY,matter_id TEXT,source_id TEXT,rule TEXT,status TEXT,reason TEXT);
        CREATE TABLE IF NOT EXISTS summaries(id TEXT PRIMARY KEY,matter_id TEXT,body TEXT,status TEXT,revision INTEGER,created TEXT);
        CREATE TABLE IF NOT EXISTS decisions(id TEXT PRIMARY KEY,matter_id TEXT,actor TEXT,decision TEXT,note TEXT,created TEXT);
        CREATE TABLE IF NOT EXISTS audit(id TEXT PRIMARY KEY,matter_id TEXT,actor TEXT,action TEXT,before TEXT,after TEXT,created TEXT);''');db().commit()
    with app.app_context():init()
    def now():return datetime.now(timezone.utc).isoformat()
    def uid():return uuid.uuid4().hex[:12]
    def actor():return request.headers.get('X-Actor','demo-intake')
    def role():return request.headers.get('X-Role','intake')
    def fail(msg,status=400):return jsonify(error=msg),status
    def audit(mid,action,before='',after=''):
        db().execute('INSERT INTO audit VALUES(?,?,?,?,?,?,?)',(uid(),mid,actor(),action,str(before),str(after),now()))
    def matter(mid):
        row=db().execute('SELECT * FROM matters WHERE id=?',(mid,)).fetchone()
        if not row:return None
        if role()!='admin' and row['owner']!=actor() and role()!='attorney':return None
        return row
    def asdict(rows):return [dict(r) for r in rows]
    def mark_stale(mid):
        db().execute("UPDATE matters SET revision=revision+1 WHERE id=?",(mid,))
        db().execute("UPDATE summaries SET status='Stale' WHERE matter_id=?",(mid,))
        db().execute("UPDATE tasks SET status='Needs Recheck' WHERE matter_id=? AND status='Done'",(mid,))
    @app.get('/')
    def home():
        return render_template('index.html')
    @app.get('/api/matters')
    def list_matters():
        rows = db().execute(
            'SELECT * FROM matters ORDER BY created DESC'
        ).fetchall()
        return jsonify([dict(row) for row in rows])
    @app.post('/api/matters')
    def create():
        d=request.get_json(silent=True) or {}
        if not d.get('client'):return fail('client required')
        mid=uid();db().execute('INSERT INTO matters(id,client,contact,channel,incident_date,incident_type,account,insurer,owner,created) VALUES(?,?,?,?,?,?,?,?,?,?)',(mid,d['client'],d.get('contact',''),d.get('channel','web'),d.get('incident_date',''),d.get('incident_type',''),d.get('account',''),d.get('insurer',''),actor(),now()));audit(mid,'matter.created',after=d['client']);db().commit();return jsonify(id=mid),201
    @app.get('/api/matters/<mid>')
    def getmatter(mid):
        m=matter(mid)
        if not m:return fail('not found or forbidden',404)
        result=dict(m)
        for key,table in [('sources','sources'),('candidates','candidates'),('tasks','tasks'),('alerts','alerts'),('summaries','summaries'),('decisions','decisions'),('audit','audit')]:result[key]=asdict(db().execute(f'SELECT * FROM {table} WHERE matter_id=?',(mid,)))
        result['missing']=[field for field in ('incident_date','insurer') if not m[field]]
        return jsonify(result)
    @app.post('/api/matters/<mid>/sources')
    def source(mid):
        if not matter(mid):return fail('not found or forbidden',404)
        d=request.get_json(silent=True) or {};s=d.get('text','');filename=d.get('filename','source.txt')
        if not isinstance(s,str) or not s.strip() or len(s)>100000:return fail('text required, maximum 100000 characters')
        if not filename.endswith('.txt'):return fail('prototype supports text files only')
        ai_results = []
        if app.config.get("AI_ENABLED"):
            try:
                from .ai_extractor import extract_candidates
                ai_results = extract_candidates(s)
            except Exception:
                app.logger.warning("AI extraction failed")
                return fail("AI analysis unavailable. Please retry.", 503)
        sid=uid();digest=hashlib.sha256(s.encode()).hexdigest();existing=db().execute('SELECT id FROM sources WHERE matter_id=? AND sha256=?',(mid,digest)).fetchone()
        version=db().execute('SELECT COUNT(*) FROM sources WHERE matter_id=? AND filename=?',(mid,filename)).fetchone()[0]+1
        db().execute('INSERT INTO sources VALUES(?,?,?,?,?,?,?,?)',(sid,mid,filename,'text/plain',digest,version,s,now()))
        found = []
        if app.config.get("AI_ENABLED"):
            for item in ai_results:
                cid = uid()
                db().execute(
                    'INSERT INTO candidates(id,matter_id,source_id,field,value,span) VALUES(?,?,?,?,?,?)',
                    (cid,mid,sid,item['field'],item['value'],item['span'])
                )
                found.append(dict(
                    id=cid,field=item['field'],
                    value=item['value'],source_id=sid,
                    status='Unreviewed'
                ))
            audit(mid,'ai.extraction',after=len(found))
        else:
            # Candidate-only extraction: explicit labeled text, never an autonomous decision.
            found=[]
            for field,pattern in [('incident_date',r'(?im)^incident date:\s*(\d{4}-\d{2}-\d{2})'),('client',r'(?im)^client:\s*([^\n]+)'),('amount',r'(?im)^amount:\s*(\$[\d,.]+)'),('treatment',r'(?im)^treatment:\s*([^\n]+)')]:
                for match in re.finditer(pattern,s):
                    value=match.group(1).strip();cid=uid();db().execute('INSERT INTO candidates(id,matter_id,source_id,field,value,span) VALUES(?,?,?,?,?,?)',(cid,mid,sid,field,value,match.group(0)));found.append(dict(id=cid,field=field,value=value,source_id=sid,status='Unreviewed'))
        if re.search(r'(?i)hearing tomorrow|urgent callback',s):
            if not db().execute("SELECT 1 FROM alerts WHERE matter_id=? AND rule='urgent-review' AND status='Open'",(mid,)).fetchone():db().execute('INSERT INTO alerts VALUES(?,?,?,?,?,?)',(uid(),mid,sid,'urgent-review','Open','Synthetic keyword requires attorney review; not a legal deadline'))
        mark_stale(mid);audit(mid,'source.added',after=sid);db().commit();return jsonify(id=sid,duplicate_of=existing['id'] if existing else None,version=version,candidates=found),201
    @app.post('/api/candidates/<cid>/review')
    def review(cid):
        c=db().execute('SELECT * FROM candidates WHERE id=?',(cid,)).fetchone()
        if not c or not matter(c['matter_id']):return fail('not found or forbidden',404)
        if role() not in ('paralegal','attorney','admin'):return fail('reviewer role required',403)
        d=request.get_json(silent=True) or {};action=d.get('action');states={'accept':'Verified','correct':'Corrected','reject':'Rejected','more_info':'Needs Review'}
        if action not in states:return fail('invalid action')
        value=d.get('value',c['value']) if action=='correct' else c['value']
        if action=='correct' and not str(value).strip():return fail('corrected value required')
        db().execute('UPDATE candidates SET status=?,value=?,reviewer=? WHERE id=?',(states[action],value,actor(),cid));mark_stale(c['matter_id']);audit(c['matter_id'],'candidate.review',f"{c['status']}:{c['value']}",f'{states[action]}:{value}');db().commit();return jsonify(id=cid,status=states[action],value=value)
    @app.post('/api/matters/<mid>/tasks')
    def task(mid):
        if not matter(mid):return fail('not found or forbidden',404)
        d=request.get_json(silent=True) or {}
        if not d.get('title') or not d.get('owner'):return fail('title and owner required')
        tid=uid();db().execute('INSERT INTO tasks VALUES(?,?,?,?,?,?,?)',(tid,mid,d['title'],d['owner'],d.get('due',''), 'Open',d.get('source_id')));audit(mid,'task.created',after=tid);db().commit();return jsonify(id=tid),201
    @app.post('/api/matters/<mid>/summary')
    def summary(mid):
        if not matter(mid):return fail('not found or forbidden',404)
        rows=db().execute('SELECT field,value,status,source_id FROM candidates WHERE matter_id=?',(mid,)).fetchall();sections={'Verified':[],'Unreviewed':[],'Needs Review':[],'Rejected':[],'Corrected':[],'Conflict':[]}
        for r in rows:sections[r['status']].append(f"{r['field']}: {r['value']} [source {r['source_id']}]")
        body='\n\n'.join(k+'\n'+'\n'.join(v) for k,v in sections.items() if v);m=matter(mid);si=uid();db().execute('INSERT INTO summaries VALUES(?,?,?,?,?,?)',(si,mid,body,'Draft',m['revision'],now()));audit(mid,'summary.created',after=si);db().commit();return jsonify(id=si,status='Draft',body=body),201
    @app.post('/api/matters/<mid>/decision')
    def decision(mid):
        if not matter(mid):return fail('not found or forbidden',404)
        if role()!='attorney':return fail('attorney only',403)
        d=request.get_json(silent=True) or {}
        if d.get('decision') not in ('accept','decline','defer'):return fail('invalid decision')
        did=uid();db().execute('INSERT INTO decisions VALUES(?,?,?,?,?,?)',(did,mid,actor(),d['decision'],d.get('note',''),now()));audit(mid,'attorney.decision',after=d['decision']);db().commit();return jsonify(id=did,decision=d['decision']),201
    return app
    