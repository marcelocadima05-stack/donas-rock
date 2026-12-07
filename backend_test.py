import requests, uuid, time, sys
BASE = open('/app/frontend/.env').read().split('REACT_APP_BACKEND_URL=')[1].split()[0] + '/api'
res = []
def chk(name, ok, info=""):
    res.append(ok); print(("PASS" if ok else "FAIL"), name, info)

r = requests.get(f"{BASE}/"); chk("health", r.status_code==200, r.text)
r = requests.get(f"{BASE}/events"); chk("events 32", r.status_code==200 and len(r.json())==32, len(r.json()))
slug = r.json()[0]['slug']
r2 = requests.get(f"{BASE}/events/{slug}"); chk("event by slug", r2.status_code==200)
r = requests.get(f"{BASE}/venues"); chk("venues 8", r.status_code==200 and len(r.json())==8, len(r.json()))
r = requests.post(f"{BASE}/admin/login", json={"username":"donas","password":"wrong"}); chk("admin bad login 401", r.status_code==401)
r = requests.post(f"{BASE}/admin/login", json={"username":"donas","password":"Seinao10@@"}); chk("admin login", r.status_code==200 and 'token' in r.json())
tok = r.json()['token']; H={"Authorization":f"Bearer {tok}"}
r = requests.get(f"{BASE}/admin/stats"); chk("stats unauth 401", r.status_code==401)
r = requests.get(f"{BASE}/admin/stats", headers=H); chk("admin stats", r.status_code==200, str(r.json())[:300])
for p in ["admin/orders","admin/events","admin/users","admin/activity"]:
    r = requests.get(f"{BASE}/{p}", headers=H); chk(p, r.status_code==200)
gid = "TEST_"+uuid.uuid4().hex
payload = {"event_slug":"the-weeknd","event_title":"THE WEEKND","event_subtitle":"AFTER HOURS TIL DAWN","venue":"Estádio MorumBIS","poster":"/x.png","session_label":"12 DE SETEMBRO","sector_name":"Pista","qty":2,"half":0,"with_insurance":False,"subtotal":780.0,"service_fee":93.6,"insurance_amount":0,"total":873.6,"customer_name":"TEST_ Mariana Souza","customer_email":"delivered@resend.dev","billing":{"fullName":"Mariana Souza","email":"delivered@resend.dev","cpf":"123.456.789-09"},"items":[{"sector":"Pista","ticket":"Inteira","unit":390.0,"qty":2}]}
r = requests.post(f"{BASE}/orders", json=payload, headers={"X-Guest-Id":gid}); chk("create order", r.status_code==200, r.text[:200])
o = r.json(); oid=o['id']; print("token", o['reservation_token'], "email_sent_id in resp:", o.get('email_sent_id'))
time.sleep(6)
r = requests.get(f"{BASE}/orders/{oid}", headers={"X-Guest-Id":gid}); d=r.json()
chk("order email_sent_id", bool(d.get('email_sent_id')), f"id={d.get('email_sent_id')} err={d.get('email_error')}")
r = requests.get(f"{BASE}/reservations/{o['reservation_token']}"); chk("reservation by token", r.status_code==200)
r = requests.get(f"{BASE}/reservations/{o['reservation_token']}/tickets-view"); chk("tickets-view", r.status_code==200 and 'html' in r.text.lower())
r = requests.get(f"{BASE}/qr/ABC123XYZ.png"); chk("qr png", r.status_code==200 and r.content[:8]==b'\x89PNG\r\n\x1a\n' and r.headers['content-type']=='image/png', len(r.content))
r = requests.get(f"{BASE}/qr/bad-code!.png"); chk("qr invalid 400/404", r.status_code in (400,404), r.status_code)
r = requests.get(f"{BASE}/admin/orders/{oid}", headers=H); chk("admin order detail", r.status_code==200)
# delete only my order
r = requests.delete(f"{BASE}/admin/orders/{oid}", headers=H); chk("cleanup order", r.status_code==200, r.text)
print(sum(res), "/", len(res))
