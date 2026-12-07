import os, time, requests, uuid
URL = [l.split('=',1)[1].strip() for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0] + "/api"
res = []
def chk(n, ok, d=""):
    res.append(ok); print(("PASS" if ok else "FAIL"), n, d)

r = requests.get(URL + "/"); chk("1 root", r.status_code==200 and r.json()=={"message":"Ticketmaster Clone API"}, r.text[:100])
r = requests.get(URL + "/events"); ev = r.json() if r.status_code==200 else []
chk("2 events", r.status_code==200 and len(ev)==32, f"count={len(ev)}")
r = requests.get(URL + "/venues"); vn = r.json() if r.status_code==200 else []
chk("2b venues", r.status_code==200 and len(vn)==8, f"count={len(vn)}")
r = requests.post(URL + "/admin/login", json={"username":"donas","password":"Seinao10@@"})
tok = r.json().get("token") if r.status_code==200 else None
chk("3 admin login", bool(tok) and tok.count(".")==2, r.text[:80])
r = requests.get(URL + "/admin/stats", headers={"Authorization": f"Bearer {tok}"})
chk("4 admin stats", r.status_code==200, f"{r.status_code} {r.text[:150]}")
gid = "g_test_" + uuid.uuid4().hex[:8]
payload = {"event_slug":"the-weeknd","event_title":"TEST_THE WEEKND","event_subtitle":"AFTER HOURS TIL DAWN","venue":"Estádio MorumBIS","poster":"/p.jpg","session_label":"12 DE SETEMBRO","sector_name":"Pista","qty":1,"half":0,"with_insurance":False,"subtotal":390.0,"service_fee":58.5,"insurance_amount":0.0,"total":448.5,"customer_name":"TEST_Mariana Souza","customer_email":"delivered@resend.dev","billing":{"fullName":"TEST_Mariana Souza","email":"delivered@resend.dev","cpf":"123.456.789-09"}}
r = requests.post(URL + "/orders", json=payload, headers={"X-Guest-Id": gid})
oid=None
chk("5a create order", r.status_code==200, r.text[:200])
if r.status_code==200:
    oid=r.json()["id"]; tk=r.json()["reservation_token"]
    time.sleep(8)
    r = requests.get(URL + f"/admin/orders/{oid}", headers={"Authorization": f"Bearer {tok}"})
    d = r.json() if r.status_code==200 else {}
    chk("5b email sent", bool(d.get("email_sent_id")) and not d.get("email_error"), f"id={d.get('email_sent_id')} at={d.get('email_sent_at')} err={d.get('email_error')}")
    r = requests.delete(URL + f"/admin/orders/{oid}", headers={"Authorization": f"Bearer {tok}"})
    print("cleanup", r.status_code)
r = requests.get(URL + "/qr/ABC123xyz.png")
chk("6 qr", r.status_code==200 and r.headers.get("content-type","").startswith("image/png") and r.content[:8]==b"\x89PNG\r\n\x1a\n", r.headers.get("content-type"))
print(all(res))
