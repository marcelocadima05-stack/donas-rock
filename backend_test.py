import requests, uuid, re, os
URL = [l.split('=',1)[1].strip() for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0] + '/api'
res = []
def chk(n, ok, info=''):
    res.append(ok); print(('PASS' if ok else 'FAIL'), n, info)
def payload(email=None):
    p = dict(event_slug="donas-rock-sp", event_title="TEST_Donas Rock Sao Paulo", event_subtitle="Turnê", venue="Espaço Unimed, São Paulo",
             poster="https://example.com/p.jpg", session_label="Sáb, 10 Mai 2026 21:00", sector_name="Pista", qty=3, half=1,
             subtotal=450.0, service_fee=45.0, total=495.0, customer_name="TEST_Mariana Souza")
    if email: p["customer_email"] = email
    return p
def strip(h): return re.sub(r'<script>\(function\(\)\{function c\(\).*?</script>','',h,flags=re.S)
def codes(html):
    return sorted(set(re.findall(r'\b[A-Z0-9]{8,}(?:-[A-Z0-9]+)*\b', html)))

g1 = "test-" + uuid.uuid4().hex
r = requests.post(f"{URL}/orders", json=payload(), headers={"X-Guest-Id": g1})
chk("1 create order no email", r.status_code == 200, r.text[:200])
o1 = r.json(); t1 = o1["reservation_token"]
r1 = requests.get(f"{URL}/reservations/{t1}/tickets-view")
chk("2 tickets-view 200 html", r1.status_code == 200 and 'text/html' in r1.headers.get('content-type',''), f"{r1.status_code} {r1.text[:150]}")
chk("2b content has Pagamento confirmado + title", "Pagamento confirmado" in r1.text and "Donas Rock" in r1.text)
chk("2c no error text", "Ingressos ainda não disponíveis" not in r1.text)
r2 = requests.get(f"{URL}/reservations/{t1}/tickets-view")
c1, c2 = codes(r1.text), codes(r2.text)
print(" codes sample:", c1[:8])
chk("3 idempotent identical body/codes", r2.status_code == 200 and  strip(r1.text) == strip(r2.text))
# extract qr urls
q1 = re.findall(r'(?:data=|chl=)([^"&\']+)', r1.text); q2 = re.findall(r'(?:data=|chl=)([^"&\']+)', r2.text)
print(" qr:", q1[:3]); chk("3b qr strings equal", q1 == q2)

g2 = "test-" + uuid.uuid4().hex
r = requests.post(f"{URL}/orders", json=payload("delivered@resend.dev"), headers={"X-Guest-Id": g2})
chk("4 create order w/ email", r.status_code == 200)
o2 = r.json()
s = requests.post(f"{URL}/orders/{o2['id']}/schedule-ticket-email", headers={"X-Guest-Id": g2})
chk("4b schedule ok", s.status_code == 200 and s.json().get("ok") is True and s.json().get("scheduled") is True, s.text[:200])
v = requests.get(f"{URL}/reservations/{o2['reservation_token']}/tickets-view")
chk("4c tickets-view immediately 200", v.status_code == 200 and "Pagamento confirmado" in v.text, f"{v.status_code}")
v2 = requests.get(f"{URL}/reservations/{o2['reservation_token']}/tickets-view")
chk("4d idempotent after schedule", strip(v.text) == strip(v2.text))

d = requests.get(f"{URL}/reservations/{t1}")
chk("5 reservation details", d.status_code == 200 and d.json()["id"] == o1["id"] and d.json()["event_title"] == o1["event_title"], d.text[:120])
for tok in ["deadbeef"*4, "short"]:
    for suffix in ["", "/tickets-view"]:
        n = requests.get(f"{URL}/reservations/{tok}{suffix}")
        chk(f"6 unknown token {tok}{suffix}", n.status_code == 404 and "Reserva não encontrada" in n.text, f"{n.status_code} {n.text[:80]}")
print(all(res), sum(res), len(res))
