import requests, time, json
B="http://localhost:8001/api"
ts=int(time.time())
body={"event_slug":"rio-carnaval-2027","event_title":"Donas Rock in Rio 2027","event_subtitle":"Cidade do Rock - Rio de Janeiro","venue":"Cidade do Rock, Av. Salvador Allende, 6555","poster":"/rir-images/slide-1.jpg","session_label":"13/09/2027 às 20:00","sector_name":"Camarote Allegria - Solidário","qty":3,"half":0,"with_insurance":False,"subtotal":750.0,"service_fee":150.0,"insurance_amount":0.0,"total":900.0,"customer_name":"Teste Automatizado","customer_email":"backend-test@example.com","billing":{"firstName":"Teste","lastName":"Automatizado","fullName":"Teste Automatizado","cpf":"000.000.000-00","email":"backend-test@example.com","street":"Rua Teste","number":"100","neighborhood":"Centro","city":"Rio de Janeiro","province":"RJ","zipcode":"20000-000"}}
ids=[]
Ho={"X-Guest-Id":f"g_owner_{ts}"}
r=requests.post(f"{B}/orders",json=body,headers=Ho);print(r.status_code);oid=r.json()["id"];ids.append(oid)
r=requests.post(f"{B}/orders/{oid}/schedule-ticket-email",headers={"X-Guest-Id":f"g_outro_{ts}"});print("T4",r.status_code,r.text)
r=requests.post(f"{B}/orders/{oid}/schedule-ticket-email",headers=Ho);print("T4 owner sanity",r.status_code,r.text)
H6={"X-Guest-Id":f"g_t6_{ts}"}
r=requests.post(f"{B}/orders",json=body,headers=H6);o6=r.json()["id"];ids.append(o6)
r=requests.post(f"{B}/orders/{o6}/schedule-ticket-email",headers=H6);print("T6 sched",r.status_code,r.text)
r=requests.get(f"{B}/orders/{o6}",headers=H6);print("T6 get",r.status_code)
d=r.json();print({k:v for k,v in d.items() if k.startswith("ticket_email")})
print(ids)
