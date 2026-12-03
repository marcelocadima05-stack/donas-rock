import time
import uuid
import requests
from dotenv import dotenv_values

# Only the public URL key is extracted; no other env values are read/printed.
BASE = dotenv_values("/app/frontend/.env").get("REACT_APP_BACKEND_URL", "").rstrip("/") + "/api"

PAYLOAD = {
    "event_slug": "rio-carnaval",
    "event_title": "Rio Carnaval 2027 — Magia Sem Fim",
    "event_subtitle": "Magia Sem Fim",
    "venue": "Sambódromo do Rio",
    "poster": "/rir-images/rio-carnaval-mapa.webp",
    "session_label": "06/02/2027 · Sábado",
    "sector_name": "Camarote Lounge Viradouro - Setor 04 · Lugar livre",
    "qty": 4,
    "with_insurance": True,
    "subtotal": 6000,
    "service_fee": 0,
    "insurance_amount": 120,
    "total": 6120,
    "customer_name": "BRENO GOUVEIA",
    "customer_email": "delivered@resend.dev",
    "billing": {"firstName": "BRENO", "lastName": "GOUVEIA", "email": "delivered@resend.dev",
                "zipcode": "66060-300", "province": "PA", "city": "BELÉM",
                "neighborhood": "FÁTIMA", "street": "PASSAGEM LIZETE", "number": "12"},
}

results = []
created = []


def check(name, cond, info=""):
    results.append((name, bool(cond)))
    print(("PASS" if cond else "FAIL"), name, info)


def main():
    r = requests.get(f"{BASE}/")
    check("GET /api/", r.status_code == 200 and r.json() == {"message": "Ticketmaster Clone API"}, f"{r.status_code} {r.text[:80]}")

    # admin login: try the spec'd email creds first, then username creds from test_credentials.md
    token = None
    r = requests.post(f"{BASE}/admin/login", json={"email": "admin@ticketmaster.com.br", "password": "admin123"})
    print("admin login (email creds):", r.status_code)
    if r.status_code != 200:
        r = requests.post(f"{BASE}/admin/login", json={"username": "donas", "password": "Seinao10@@"})
        print("admin login (donas creds):", r.status_code)
    if r.status_code == 200:
        token = r.json().get("token")
    check("admin login", token)
    H = {"Authorization": f"Bearer {token}"} if token else {}

    # 1. with email
    g = str(uuid.uuid4())
    r = requests.post(f"{BASE}/orders", json=PAYLOAD, headers={"X-Guest-Id": g, "Content-Type": "application/json"})
    check("POST /orders (with email) 200", r.status_code == 200, r.status_code)
    o1 = r.json()
    created.append(o1.get("id"))
    check("order_number 8 digits", str(o1.get("order_number", "")).isdigit() and len(str(o1["order_number"])) == 8, o1.get("order_number"))
    tok = o1.get("reservation_token", "")
    check("reservation_token hex ~32", len(tok) == 32 and all(c in "0123456789abcdef" for c in tok), tok)
    check("customer_email echoed", o1.get("customer_email") == "delivered@resend.dev")
    check("billing echoed", o1.get("billing") == PAYLOAD["billing"])
    check("status pending / poster / venue", o1.get("status") == "pending" and o1.get("poster") == PAYLOAD["poster"] and o1.get("venue") == PAYLOAD["venue"])
    check("id present", bool(o1.get("id")))

    # 2. without email
    p2 = {k: v for k, v in PAYLOAD.items() if k != "customer_email"}
    p2["billing"] = {k: v for k, v in PAYLOAD["billing"].items() if k != "email"}
    r = requests.post(f"{BASE}/orders", json=p2, headers={"X-Guest-Id": str(uuid.uuid4())})
    check("POST /orders (no email) 200", r.status_code == 200, r.status_code)
    o2 = r.json()
    created.append(o2.get("id"))
    check("no-email token present", bool(o2.get("reservation_token")))
    check("no-email customer_email None", o2.get("customer_email") is None, o2.get("customer_email"))

    time.sleep(4)

    r = requests.get(f"{BASE}/admin/orders/{o1['id']}", headers=H)
    check("admin GET order1 200", r.status_code == 200, r.status_code)
    if r.status_code == 200:
        d = r.json()
        print("  email_sent_id set:", bool(d.get("email_sent_id")), "| email_sent_at:", d.get("email_sent_at"), "| email_error:", d.get("email_error"))
        check("order1 email_sent_id non-empty", bool(d.get("email_sent_id")))
        check("order1 email_sent_at set", bool(d.get("email_sent_at")))
        check("order1 email_error null", d.get("email_error") is None)
    r = requests.get(f"{BASE}/admin/orders/{o2['id']}", headers=H)
    check("admin GET order2 200", r.status_code == 200, r.status_code)
    if r.status_code == 200:
        d = r.json()
        check("order2 no email fields", d.get("email_sent_id") is None and d.get("email_sent_at") is None and d.get("email_error") is None,
              (d.get("email_sent_id"), d.get("email_sent_at"), d.get("email_error")))

    # 3. reservations
    r = requests.get(f"{BASE}/reservations/{tok}")
    check("GET reservations valid 200", r.status_code == 200, r.status_code)
    if r.status_code == 200:
        d = r.json()
        check("reservation id/email match", d.get("id") == o1["id"] and d.get("customer_email") == "delivered@resend.dev")
    r = requests.get(f"{BASE}/reservations/naoexiste1234567890abcdef")
    check("reservations invalid 404 msg", r.status_code == 404 and r.json().get("detail") == "Reserva não encontrada", r.text[:80])
    r = requests.get(f"{BASE}/reservations/xx")
    check("reservations short 404", r.status_code == 404, r.status_code)

    # cleanup created TEST orders by id (admin)
    for oid in created:
        if oid and token:
            requests.delete(f"{BASE}/admin/orders/{oid}", headers=H)

    fails = [n for n, ok in results if not ok]
    print("\nTOTAL", len(results), "FAILED", len(fails), fails)


main()
