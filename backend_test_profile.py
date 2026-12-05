import requests, uuid, os
base=[l.split('=',1)[1].strip() for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0]+'/api'
g='g_backendtest_'+uuid.uuid4().hex[:8]; H={'X-Guest-Id':g}
def order(b, items):
    p=dict(event_slug="rio-carnaval-2027",event_title="TEST_ Rio Carnaval 2027",venue="Sambodromo",poster="x.jpg",session_label="Dom",sector_name="Camarote",qty=2,subtotal=200.0,service_fee=20.0,total=220.0,billing=b,items=items)
    return requests.post(base+'/orders',json=p,headers=H)
b1=dict(firstName="Mariana",lastName="Souza",email="delivered@resend.dev",cpf="123.456.789-09",dob="1990-05-12",zipcode="20040-020",province="RJ",city="Rio de Janeiro",neighborhood="Centro",street="Av. Rio Branco",number="100",addressLine2="Apto 5")
b2=dict(firstName="Carlos",lastName="Lima",email="delivered@resend.dev",cpf="987.654.321-00",dob="1985-11-03",zipcode="01310-100",province="SP",city="Sao Paulo",neighborhood="Bela Vista",street="Av. Paulista",number="900",addressLine2="")
items=[{"sector":"Camarote","ticket":"Inteira","unit":100.0,"qty":2}]
r=requests.get(base+'/profile',headers=H); print(1,r.status_code,r.json()); assert r.status_code==200 and r.json()=={"billing":None}
r1=order(b1,items); print(2,r1.status_code,r1.json().get('id'),r1.json().get('order_number')); assert r1.status_code==200
r=requests.get(base+'/profile',headers=H); print(3,r.status_code,r.json()); assert r.json()=={"billing":b1}
r2=order(b2,items); assert r2.status_code==200
r=requests.get(base+'/profile',headers=H); print(4,r.json()); assert r.json()=={"billing":b2}
r=requests.get(base+'/profile',headers={'X-Guest-Id':'g_backendtest_unused_'+uuid.uuid4().hex[:6]}); print(5,r.status_code,r.json()); assert r.json()=={"billing":None}
r=requests.get(base+'/profile'); print(6,r.status_code,r.text); assert r.status_code==400
r=requests.get(base+'/orders',headers=H); l=r.json(); print(7,r.status_code,len(l),[o['billing']['firstName'] for o in l])
ids={r1.json()['id']:b1,r2.json()['id']:b2}
assert len(l)==2 and all(o['billing']==ids[o['id']] for o in l)
for i,b in ids.items():
    r=requests.get(base+f'/orders/{i}',headers=H); print(8,r.status_code,r.json()['billing']==b); assert r.json()['billing']==b
print("ALL PASS", list(ids))
