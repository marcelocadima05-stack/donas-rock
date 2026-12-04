import os, time, requests, json

BASE = [l.split("=", 1)[1].strip() for l in open("/app/frontend/.env") if l.startswith("REACT_APP_BACKEND_URL")][0] + "/api"
tok = requests.post(f"{BASE}/admin/login", json={"username": "donas", "password": "Seinao10@@"}).json()["token"]
H = {"Authorization": f"Bearer {tok}"}


def payload(**kw):
    p = {
        "event_slug": "allegria", "event_title": "TEST_Rio Carnaval 2027", "event_subtitle": "Magia Sem Fim",
        "venue": "Marquês de Sapucaí", "poster": "https://example.com/p.jpg",
        "session_label": "06/02/2027", "sector_name": "Camarote Allegria - Feminino",
        "qty": 2, "half": 0, "with_insurance": False, "subtotal": 4280.0, "service_fee": 300.0,
        "total": 4580.0, "customer_name": "TEST_Mariana Souza Almeida",
    }
    p.update(kw)
    return p


def get(oid):
    r = requests.get(f"{BASE}/admin/orders", headers=H)
    data = r.json()
    lst = data if isinstance(data, list) else data.get("orders", data.get("items", []))
    return next((o for o in lst if o["id"] == oid), None)


ids = []
res = {}
r = requests.post(f"{BASE}/orders", json=payload(customer_email="delivered@resend.dev"), headers={"X-Guest-Id": "TEST_guest_emailcheck"})
print("create w/ email", r.status_code)
o = r.json(); ids.append(o["id"])
r2 = requests.post(f"{BASE}/orders", json=payload(customer_name="TEST_Sem Email"), headers={"X-Guest-Id": "TEST_guest_emailcheck"})
print("create w/o email", r2.status_code)
o2 = r2.json(); ids.append(o2["id"])
time.sleep(6)
a = get(o["id"]); b = get(o2["id"])
print("WITH EMAIL:", {k: a.get(k) for k in ("customer_email", "email_sent_id", "email_sent_at", "email_error")})
print("NO EMAIL:", {k: b.get(k) for k in ("customer_email", "email_sent_id", "email_sent_at", "email_error")})
ok1 = bool(a.get("email_sent_id")) and a.get("email_sent_at") and not a.get("email_error")
ok2 = not b.get("email_sent_id") and not b.get("email_error")
print("PASS_WITH_EMAIL", bool(ok1), "PASS_NO_EMAIL", ok2)
for i in ids:
    print("delete", i, requests.delete(f"{BASE}/admin/orders/{i}", headers=H).status_code)
