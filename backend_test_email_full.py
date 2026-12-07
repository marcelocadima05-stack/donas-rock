import requests, uuid, time
BASE = open('/app/frontend/.env').read().split('REACT_APP_BACKEND_URL=')[1].split()[0] + '/api'
res = []
def chk(name, ok, info=""):
    res.append(ok); print(("PASS" if ok else "FAIL"), name, info)

r = requests.get(f"{BASE}/"); chk("health", r.status_code == 200, r.text)
r = requests.get(f"{BASE}/events"); chk("events 32", r.status_code == 200 and len(r.json()) == 32, len(r.json()))
r = requests.get(f"{BASE}/venues"); chk("venues 8", r.status_code == 200 and len(r.json()) == 8, len(r.json()))
r = requests.post(f"{BASE}/admin/login", json={"username": "donas", "password": "Seinao10@@"})
chk("admin login (painel)", r.status_code == 200 and 'token' in r.json())
tok = r.json()['token']; H = {"Authorization": f"Bearer {tok}"}
r2 = requests.post(f"{BASE}/admin/login", json={"email": "donas@donasrock.com.br", "password": "Seinao10@@"})
print("admin login via email payload ->", r2.status_code, r2.text[:150])
for p in ["admin/stats", "admin/orders", "admin/activity"]:
    r = requests.get(f"{BASE}/{p}", headers=H); chk(p, r.status_code == 200, str(r.json())[:120])

gid = "TEST_" + uuid.uuid4().hex
payload = {"event_slug": "the-weeknd", "event_title": "THE WEEKND", "event_subtitle": "AFTER HOURS TIL DAWN", "venue": "Estádio MorumBIS", "poster": "/x.png", "session_label": "12 DE SETEMBRO", "sector_name": "Pista", "qty": 2, "half": 0, "with_insurance": False, "subtotal": 780.0, "service_fee": 93.6, "insurance_amount": 0, "total": 873.6, "customer_name": "TEST_ Mariana Souza", "customer_email": "delivered@resend.dev", "billing": {"fullName": "Mariana Souza", "email": "delivered@resend.dev", "cpf": "123.456.789-09"}, "items": [{"sector": "Pista", "ticket": "Inteira", "unit": 390.0, "qty": 2}]}
H1 = {"X-Guest-Id": gid}
r = requests.post(f"{BASE}/orders", json=payload, headers=H1); chk("create order 1", r.status_code == 200, r.text[:100])
o = r.json(); oid = o['id']; tok_res = o['reservation_token']
# second order for reminder (pending, no pix stage)
gid2 = "TEST_" + uuid.uuid4().hex
r = requests.post(f"{BASE}/orders", json=payload, headers={"X-Guest-Id": gid2}); chk("create order 2 (reminder)", r.status_code == 200)
o2 = r.json(); oid2 = o2['id']
print("ORDER_IDS", oid, oid2)
time.sleep(6)
d = requests.get(f"{BASE}/orders/{oid}", headers=H1).json()
chk("EMAIL1 email_sent_id", bool(d.get('email_sent_id')), f"id={d.get('email_sent_id')} err={d.get('email_error')}")

# email 2
r = requests.post(f"{BASE}/orders/{oid}/schedule-ticket-email", headers=H1); print(r.status_code, r.text)
chk("schedule ticket email", r.status_code == 200 and r.json().get('scheduled') is True)
r = requests.post(f"{BASE}/orders/{oid}/schedule-ticket-email", headers=H1); print(r.status_code, r.text)
chk("schedule idempotent", r.status_code == 200 and r.json().get('scheduled') is False)

# email 3
r = requests.post(f"{BASE}/admin/orders/{oid2}/remind", headers=H); print(r.status_code, r.text)
chk("EMAIL3 reminder", r.status_code == 200 and r.json().get('ok') and r.json().get('message_id'), r.text[:200])
d2 = requests.get(f"{BASE}/admin/orders/{oid2}", headers=H).json()
print("reminder fields", d2.get('last_reminder_id'), d2.get('last_reminder_error'), d2.get('reminders_sent'))

r = requests.get(f"{BASE}/qr/ABC123XYZ.png"); chk("qr png", r.status_code == 200 and r.content[:8] == b'\x89PNG\r\n\x1a\n', len(r.content))
r = requests.get(f"{BASE}/reservations/{tok_res}"); chk("reservation by token", r.status_code == 200 and r.json()['id'] == oid)
r = requests.get(f"{BASE}/reservations/{tok_res}/tickets-view"); chk("tickets-view", r.status_code == 200 and 'html' in r.text.lower() and 'img' in r.text.lower(), len(r.text))

time.sleep(12)
d = requests.get(f"{BASE}/admin/orders/{oid}", headers=H).json()
chk("EMAIL2 ticket_email_sent_id", bool(d.get('ticket_email_sent_id')) and not d.get('ticket_email_error'), f"id={d.get('ticket_email_sent_id')} err={d.get('ticket_email_error')}")
r = requests.post(f"{BASE}/orders/{oid}/schedule-ticket-email", headers=H1); print(r.status_code, r.text)
chk("schedule after sent -> already_sent", r.json().get('already_sent') is True)

for i in (oid, oid2):
    r = requests.delete(f"{BASE}/admin/orders/{i}", headers=H); chk("cleanup " + i, r.status_code == 200)
print(sum(res), "/", len(res))
