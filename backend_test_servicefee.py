import requests, uuid, time, sys, re
sys.path.insert(0,'/app/backend')
BASE = "http://localhost:8001/api"
res=[]
def chk(n, ok, info=""):
    res.append(ok); print(("PASS" if ok else "FAIL"), n, info)
chk("health", requests.get(f"{BASE}/").status_code==200)
chk("events 32", len(requests.get(f"{BASE}/events").json())==32)
chk("venues 8", len(requests.get(f"{BASE}/venues").json())==8)
r=requests.post(f"{BASE}/admin/login", json={"username":"donas","password":"Seinao10@@"}); chk("admin login", r.status_code==200)
H={"Authorization":"Bearer "+r.json()['token']}
gid="TEST_"+uuid.uuid4().hex; H1={"X-Guest-Id":gid}
payload={"event_slug":"sandy-junior","event_title":"Sandy & Junior","event_subtitle":"Nada É Por Acaso","venue":"Nubank Parque","poster":"/x.png","session_label":"29.07.27","sector_name":"Pista Premium","qty":1,"half":0,"with_insurance":False,"subtotal":690.0,"service_fee":138.0,"insurance_amount":0,"total":828.0,"customer_name":"TEST_ Mariana Souza","customer_email":"delivered@resend.dev","billing":{"fullName":"Mariana Souza","email":"delivered@resend.dev","cpf":"123.456.789-09"},"items":[{"sector":"Pista Premium","ticket":"Inteira","unit":690.0,"fee":138.0,"qty":1}]}
r=requests.post(f"{BASE}/orders", json=payload, headers=H1); chk("create order", r.status_code==200, r.text[:150])
o=r.json(); oid=o['id']; print("ORDER", oid, o['order_number'])
chk("POST resp service_fee=138,total=828", o['service_fee']==138 and o['total']==828, f"{o['service_fee']} {o['total']}")
g=requests.get(f"{BASE}/orders/{oid}", headers=H1).json()
chk("GET persisted service_fee/total", g['service_fee']==138 and g['total']==828 and g['subtotal']==690, f"{g['service_fee']} {g['total']} {g['subtotal']}")
chk("items fee persisted", g.get('items') and g['items'][0].get('fee')==138, str(g.get('items')))
time.sleep(6)
g=requests.get(f"{BASE}/orders/{oid}", headers=H1).json()
chk("email_sent_id", bool(g.get('email_sent_id')) and not g.get('email_error'), f"id={g.get('email_sent_id')} err={g.get('email_error')}")
# email body check
import email_service as es
html=es._build_html(g); chk("reservation html has Taxa de serviço 138,00", "Taxa de servi" in html and "138,00" in html)
print("from_name:", es._from_name())
chk("from_name Donas Rock Ingressos", es._from_name()=="Donas Rock Ingressos")
g2=requests.get(f"{BASE}/admin/orders/{oid}", headers=H).json()
th,_=es._build_tickets_html(g2) if g2.get('ticket_codes') else (None,None)
# schedule
r=requests.post(f"{BASE}/orders/{oid}/schedule-ticket-email", headers=H1); print(r.status_code,r.text)
chk("schedule", r.status_code==200 and r.json().get('scheduled') is True)
r=requests.post(f"{BASE}/orders/{oid}/schedule-ticket-email", headers=H1); print(r.status_code,r.text)
chk("idempotent 2nd", r.status_code==200 and r.json().get('scheduled') is False)
time.sleep(14)
d=requests.get(f"{BASE}/admin/orders/{oid}", headers=H).json()
chk("ticket_email_sent_id", bool(d.get('ticket_email_sent_id')) and not d.get('ticket_email_error'), f"id={d.get('ticket_email_sent_id')} err={d.get('ticket_email_error')}")
print("ticket codes", d.get('ticket_codes'))
r=requests.post(f"{BASE}/orders/{oid}/schedule-ticket-email", headers=H1); print(r.status_code,r.text)
chk("3rd call already_sent", r.json().get('already_sent') is True)
d=requests.get(f"{BASE}/admin/orders/{oid}", headers=H).json()
print("final service_fee,total", d['service_fee'], d['total'], "email_sent_id", d.get('email_sent_id'), "ticket_email_sent_id", d.get('ticket_email_sent_id'))
tv=requests.get(f"{BASE}/reservations/{o['reservation_token']}/tickets-view"); chk("tickets-view", tv.status_code==200)
codes=d.get('ticket_codes') or []
code=codes[0] if codes else "ABC123XYZ"
if isinstance(code,dict): code=code.get('code')
q=requests.get(f"{BASE}/qr/{code}.png"); chk("qr png", q.status_code==200 and q.content[:8]==b'\x89PNG\r\n\x1a\n', f"{q.headers.get('content-type')} {len(q.content)}")
r=requests.delete(f"{BASE}/admin/orders/{oid}", headers=H); chk("cleanup", r.status_code==200)
print(sum(res),"/",len(res))
