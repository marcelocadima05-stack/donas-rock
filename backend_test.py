import requests, time, copy, json
B="http://localhost:8001/api"
ts=int(time.time())
g=f"g_test_{ts}"
body={"event_slug":"rio-carnaval-2027","event_title":"Donas Rock in Rio 2027","event_subtitle":"Cidade do Rock - Rio de Janeiro","venue":"Cidade do Rock, Av. Salvador Allende, 6555","poster":"/rir-images/slide-1.jpg","session_label":"13/09/2027 às 20:00","sector_name":"Camarote Allegria - Solidário","qty":3,"half":0,"with_insurance":False,"subtotal":750.0,"service_fee":150.0,"insurance_amount":0.0,"total":900.0,"customer_name":"Teste Automatizado","customer_email":"backend-test@example.com","billing":{"firstName":"Teste","lastName":"Automatizado","fullName":"Teste Automatizado","cpf":"000.000.000-00","email":"backend-test@example.com","street":"Rua Teste","number":"100","neighborhood":"Centro","city":"Rio de Janeiro","province":"RJ","zipcode":"20000-000"}}
H={"X-Guest-Id":g}
r=requests.post(f"{B}/orders",json=body,headers=H);print(r.status_code,r.text[:300]);oid=r.json()["id"]
def p(n,r):print(n,r.status_code,r.text)
p("T1",requests.post(f"{B}/orders/{oid}/schedule-ticket-email",headers=H))
p("T2",requests.post(f"{B}/orders/{oid}/schedule-ticket-email",headers=H))
p("T3",requests.post(f"{B}/orders/doesnotexist123/schedule-ticket-email",headers=H))
p("T4",requests.post(f"{B}/orders/{oid}/schedule-ticket-email",headers={"X-Guest-Id":"g_outro_user"}))
b2=copy.deepcopy(body);b2.pop("customer_email");b2["billing"].pop("email")
H2={"X-Guest-Id":f"g_test_{ts}_b"}
r=requests.post(f"{B}/orders",json=b2,headers=H2);print(r.status_code);o2=r.json()["id"]
p("T5",requests.post(f"{B}/orders/{o2}/schedule-ticket-email",headers=H2))
r=requests.get(f"{B}/orders/{oid}",headers=H);p("T6",r)
