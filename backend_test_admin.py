import requests, jwt
URL=[l.split('=',1)[1].strip() for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0]+'/api'
ok=True
def chk(n,c,extra=''):
    global ok; ok&=bool(c); print(('PASS' if c else 'FAIL'),n,extra)
r=requests.post(URL+'/admin/login',json={"username":"donas","password":"Seinao10@@"},timeout=30)
chk('login 200',r.status_code==200,r.text[:80]); tok=r.json().get('token','') if r.status_code==200 else ''
chk('token jwt',tok.count('.')==2)
H={'Authorization':'Bearer '+tok}
r=requests.post(URL+'/admin/login',json={"username":"donas","password":"wrong"},timeout=30)
chk('wrong pw 401',r.status_code==401 and r.json().get('detail')=="Usuário ou senha inválidos",r.text)
r=requests.post(URL+'/admin/login',json={"username":"hacker","password":"Seinao10@@"},timeout=30)
chk('wrong user 401',r.status_code==401)
for p in ['/admin/stats','/admin/visits','/admin/users','/admin/orders','/admin/events']:
    r=requests.get(URL+p,headers=H,timeout=30); chk(p+' w/ token',r.status_code==200,str(r.status_code))
    r=requests.get(URL+p,timeout=30); chk(p+' no token 401',r.status_code==401,str(r.status_code))
    r=requests.get(URL+p,headers={'Authorization':'Bearer garbage'},timeout=30); chk(p+' bad token 401',r.status_code==401)
# non-admin user token -> 403
u=requests.post(URL+'/auth/login',json={"email":"test_admincheck@example.com","password":"Pass1234"},timeout=30)
if u.status_code==200:
    r=requests.get(URL+'/admin/stats',headers={'Authorization':'Bearer '+u.json()['token']},timeout=30); chk('user token 403',r.status_code==403,str(r.status_code))
print('ALL OK' if ok else 'SOME FAILED')
