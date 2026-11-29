import pytest
from caseflow import create_app
@pytest.fixture
def client(tmp_path):
 app=create_app({'TESTING':True,'DATABASE':str(tmp_path/'db.sqlite'),'UPLOAD_DIR':str(tmp_path/'files')})
 return app.test_client()
def headers(actor='demo-intake',role='intake'):return {'X-Actor':actor,'X-Role':role}
def create(c):return c.post('/api/matters',json={'client':'Synthetic Person'},headers=headers()).json['id']
def test_end_to_end(client):
 mid=create(client);r=client.post(f'/api/matters/{mid}/sources',json={'filename':'note.txt','text':'Incident date: 2026-08-12\nHearing tomorrow'},headers=headers());assert r.status_code==201
 cid=r.json['candidates'][0]['id'];assert r.json['candidates'][0]['status']=='Unreviewed'
 assert client.post(f'/api/candidates/{cid}/review',json={'action':'accept'},headers=headers()).status_code==403
 assert client.post(f'/api/candidates/{cid}/review',json={'action':'accept'},headers=headers('demo-intake','paralegal')).json['status']=='Verified'
 assert client.post(f'/api/matters/{mid}/decision',json={'decision':'accept'},headers=headers()).status_code==403
 assert client.post(f'/api/matters/{mid}/decision',json={'decision':'defer'},headers=headers('lawyer','attorney')).status_code==201
 data=client.get(f'/api/matters/{mid}',headers=headers()).json
 assert len(data['alerts'])==1 and data['candidates'][0]['status']=='Verified' and 'insurer' in data['missing']
def test_duplicate_stale_and_isolation(client):
 mid=create(client);other=create(client);url=f'/api/matters/{mid}/sources';payload={'filename':'note.txt','text':'Amount: $100'}
 first=client.post(url,json=payload,headers=headers()).json
 assert client.post(url,json=payload,headers=headers()).json['duplicate_of']==first['id']
 assert client.get(f'/api/matters/{mid}',headers=headers('outsider')).status_code==404
 assert client.get(f'/api/matters/{other}',headers=headers()).json['sources']==[]
 client.post(f'/api/matters/{mid}/summary',headers=headers())
 client.post(url,json={'filename':'note.txt','text':'Amount: $200'},headers=headers())
 assert client.get(f'/api/matters/{mid}',headers=headers()).json['summaries'][0]['status']=='Stale'
def test_validation(client):
 mid=create(client)
 assert client.post(f'/api/matters/{mid}/sources',json={'filename':'bad.pdf','text':'a'},headers=headers()).status_code==400
 assert client.post(f'/api/matters/{mid}/sources',json={'filename':'note.txt','text':'no labeled facts'},headers=headers()).json['candidates']==[]
