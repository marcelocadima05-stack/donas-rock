import requests, time, uuid, io, re

BASE = open('/app/frontend/.env').read().split('REACT_APP_BACKEND_URL=')[1].split()[0] + '/api'
res = []
def chk(name, ok, extra=""):
    res.append((name, ok, extra)); print(("PASS" if ok else "FAIL"), name, extra)

r = requests.get(f"{BASE}/"); chk("health", r.status_code == 200, r.text[:80])
r = requests.get(f"{BASE}/events"); evs = r.json(); chk("events=32", r.status_code == 200 and len(evs) == 32, str(len(evs)))
r = requests.get(f"{BASE}/venues"); chk("venues=8", r.status_code == 200 and len(r.json()) == 8, str(len(r.json())))
r = requests.get(f"{BASE}/events/{evs[0]['slug']}"); chk("event by slug", r.status_code == 200)

# admin
r = requests.post(f"{BASE}/admin/login", json={"username": "donas", "password": "Seinao10@@"})
chk("admin login", r.status_code == 200 and "token" in r.json())
tok = r.json().get("token", "")
H = {"Authorization": f"Bearer {tok}"}
r = requests.post(f"{BASE}/admin/login", json={"username": "donas", "password": "wrong"}); chk("admin bad login 401", r.status_code == 401)
r = requests.get(f"{BASE}/admin/stats", headers=H); chk("admin stats", r.status_code == 200, r.text[:200])
r = requests.get(f"{BASE}/admin/stats"); chk("admin stats unauth", r.status_code in (401, 403))

# user auth
em = f"test_{uuid.uuid4().hex[:8]}@example.com"
r = requests.post(f"{BASE}/auth/register", json={"name": "TEST_ Mariana Souza", "email": em, "password": "Senha1234"})
chk("register", r.status_code == 200, r.text[:150])
utok = r.json().get("token"); uid = r.json().get("user", {}).get("id")
r = requests.post(f"{BASE}/auth/login", json={"email": em, "password": "Senha1234"}); chk("login", r.status_code == 200)
r = requests.post(f"{BASE}/auth/login", json={"email": em, "password": "bad"}); chk("login bad 401", r.status_code == 401)
r = requests.get(f"{BASE}/auth/me", headers={"Authorization": f"Bearer {utok}"}); chk("me", r.status_code == 200)
r = requests.post(f"{BASE}/auth/login", json={"email": "admin@ticketmaster.com.br", "password": "admin123"}); chk("seed admin user login", r.status_code == 200, r.text[:100])

# order
ev = next(e for e in evs if e.get("sectors"))
guest = "TEST_guest_" + uuid.uuid4().hex[:8]
GH = {"X-Guest-Id": guest}
body = {
    "event_slug": ev["slug"], "event_title": ev["title"], "event_subtitle": ev.get("subtitle", ""),
    "venue": ev["venue"], "poster": ev["poster"], "session_label": ev["sessions"][0]["date_label"] if ev.get("sessions") else ev["date_label"],
    "sector_name": ev["sectors"][0]["name"], "qty": 2, "half": 0, "with_insurance": False,
    "subtotal": 960.0, "service_fee": 96.0, "insurance_amount": 0, "total": 1056.0,
    "customer_name": "TEST_ Mariana Souza", "customer_email": "delivered@resend.dev",
    "billing": {"fullName": "Mariana Souza", "firstName": "Mariana", "lastName": "Souza", "email": "delivered@resend.dev", "cpf": "123.456.789-09", "phone": "(21) 99999-1234", "cep": "20040-020", "state": "RJ", "city": "Rio de Janeiro", "neighborhood": "Centro", "street": "Av. Rio Branco", "number": "100"},
    "items": [{"sector": ev["sectors"][0]["name"], "ticket": "Inteira", "unit": 480.0, "qty": 2}],
}
r = requests.post(f"{BASE}/orders", json=body); chk("order no owner 400", r.status_code == 400)
r = requests.post(f"{BASE}/orders", json=body, headers=GH); chk("create order", r.status_code == 200, r.text[:120])
o = r.json(); oid = o["id"]; token = o["reservation_token"]
time.sleep(6)
r = requests.get(f"{BASE}/orders/{oid}", headers=GH); o2 = r.json()
chk("get order", r.status_code == 200)
chk("email_sent_id filled (reservation email)", bool(o2.get("email_sent_id")) and not o2.get("email_error"), f"id={o2.get('email_sent_id')} err={o2.get('email_error')}")
r = requests.get(f"{BASE}/reservations/{token}"); chk("reservation by token", r.status_code == 200)
tv = requests.get(f"{BASE}/reservations/{token}/tickets-view")
chk("tickets-view html", tv.status_code == 200 and "<html" in tv.text.lower() and "/api/qr/" in tv.text, str(len(tv.text)))
r = requests.get(f"{BASE}/orders", headers=GH); chk("list orders", r.status_code == 200 and len(r.json()) == 1)
r = requests.get(f"{BASE}/orders/{oid}", headers={"X-Guest-Id": "TEST_other"}); print("other guest get order:", r.status_code)

# QR
m = re.findall(r"/api/qr/([A-Za-z0-9]+)\.png", tv.text)
code = m[0] if m else "ABC123XYZ"
r = requests.get(f"{BASE}/qr/{code}.png"); chk("qr png", r.status_code == 200 and r.content[:8] == b"\x89PNG\r\n\x1a\n" and r.headers.get("content-type") == "image/png", f"{len(r.content)}B code={code}")
try:
    from PIL import Image
    Image.open(io.BytesIO(r.content)).verify(); chk("qr png valid image", True)
except Exception as e:
    chk("qr png valid image", False, str(e))
r = requests.get(f"{BASE}/qr/bad-code!.png"); chk("qr invalid code 400/404", r.status_code in (400, 404, 422))

# schedule
r = requests.post(f"{BASE}/orders/{oid}/schedule-ticket-email", headers=GH); chk("schedule ticket email", r.status_code == 200 and r.json().get("scheduled") is True, r.text)
r = requests.post(f"{BASE}/orders/{oid}/schedule-ticket-email", headers=GH); chk("schedule idempotent", r.json().get("already_scheduled") is True, r.text)
r = requests.post(f"{BASE}/orders/{oid}/schedule-ticket-email", headers={"X-Guest-Id": "TEST_other"}); chk("schedule wrong guest 403", r.status_code == 403, str(r.status_code))

# remind
r = requests.post(f"{BASE}/admin/orders/{oid}/remind", headers=H); chk("admin remind", r.status_code == 200 and r.json().get("ok") and r.json().get("message_id"), r.text[:200])
r = requests.get(f"{BASE}/admin/orders/{oid}", headers=H); a = r.json(); chk("admin get order", r.status_code == 200)
chk("reminder recorded", bool(a.get("last_reminder_id")) and not a.get("last_reminder_error"), f"{a.get('last_reminder_id')} {a.get('last_reminder_error')}")
r = requests.post(f"{BASE}/admin/orders/{oid}/remind"); chk("remind unauth", r.status_code in (401, 403))

# bearer order, email from user record
b2 = dict(body); b2["customer_email"] = None; b2["billing"] = {"fullName": "x"}
r = requests.post(f"{BASE}/orders", json=b2, headers={"Authorization": f"Bearer {utok}"}); chk("order via bearer", r.status_code == 200 and r.json().get("customer_email") == em, r.text[:100])
oid2 = r.json().get("id")
time.sleep(5)
a2 = requests.get(f"{BASE}/admin/orders/{oid2}", headers=H).json()
print("bearer order reservation email:", a2.get("email_sent_id"), a2.get("email_error"))

print("\nIDS", oid, oid2, uid)
open('/tmp/ids.txt', 'w').write(f"{oid} {oid2} {uid} {em}")
print("FAILED:", [x for x in res if not x[1]])
