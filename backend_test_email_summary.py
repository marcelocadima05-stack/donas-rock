import os, sys, re, asyncio, uuid, httpx
sys.path.insert(0, '/app/backend')
os.chdir('/app/backend')
from dotenv import load_dotenv
load_dotenv('/app/backend/.env')
import email_service as es

BASE = [l.split('=', 1)[1].strip() for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0] + '/api'
GUEST = "TEST_" + uuid.uuid4().hex[:10]
res = {}

def payload(items, **kw):
    sub = sum(i['unit'] * i['qty'] for i in items)
    fee = round(sub * 0.1, 2)
    q = sum(i['qty'] for i in items)
    d = dict(event_slug="rio-carnaval-2027", event_title="Rio Carnaval 2027", event_subtitle="Magia Sem Fim",
             venue=items[0]['venue'], poster="https://example.com/p.jpg", session_label=items[0]['day'],
             sector_name=items[0]['sector'], qty=q, subtotal=sub, service_fee=fee, insurance_amount=0.0,
             total=sub + fee, customer_name="TEST_ Mariana Souza", customer_email="delivered@resend.dev",
             billing={"firstName": "Mariana", "lastName": "Souza", "street": "Rua das Laranjeiras", "number": "100",
                      "neighborhood": "Laranjeiras", "city": "Rio de Janeiro", "province": "RJ", "zipcode": "22240-003"},
             items=items)
    d.update(kw)
    return d

multi_items = [
    dict(sector="Camarote Camisa 10", ticket="Inteira", unit=3445.0, qty=2, venue="Camarote Camisa 10 — Sapucaí", day="Domingo 14/02 - Camarote Camisa 10"),
    dict(sector="Camarote Nº1", ticket="Meia", unit=1800.5, qty=1, venue="Camarote Nº1 — Sapucaí", day="Segunda 15/02 - Camarote Nº1"),
    dict(sector="Camarote Nosso Camarote", ticket="Inteira", unit=999.9, qty=3, venue="Camarote Nosso Camarote — Sapucaí", day="Segunda 15/02 - Camarote Nosso"),
]
created = []

async def main():
    async with httpx.AsyncClient(timeout=60) as c:
        h = {"X-Guest-Id": GUEST}
        # 1
        p = payload(multi_items)
        r = await c.post(f"{BASE}/orders", json=p, headers=h)
        print("1 POST multi", r.status_code, r.text[:200])
        j = r.json()
        res[1] = r.status_code == 200 and bool(j.get('id')) and bool(j.get('order_number'))
        created.append(j.get('id'))
        order1 = dict(p, order_number=j.get('order_number'))
        # 4
        sp = payload([multi_items[0]])
        r2 = await c.post(f"{BASE}/orders", json=sp, headers=h)
        print("4 POST single", r2.status_code)
        j2 = r2.json(); created.append(j2.get('id'))
        order4 = dict(sp, order_number=j2.get('order_number'))
        r2ok = r2.status_code == 200
        # cleanup attempt via GET only (no guest delete)
    # 2
    h1 = es._build_html(order1)
    heads = re.findall(r'font-weight:700;color:#026CDF;margin:[^;]+;">([^<]+)</div>', h1)
    print("headers:", heads)
    a = len([x for x in heads if 'Camarote' in x]) == 3 and all(d['day'] in heads for d in multi_items)
    lines = re.findall(r'<strong>(\d+)x</strong> ([^<]+?) <span[^>]*>\(R\$ ([\d.,]+)\)</span></td><td[^>]*><strong>R\$ ([\d.,]+)</strong>', h1)
    print("lines:", lines)
    b = lines == [("2", "Camarote Camisa 10 - Inteira", "3.445,00", "6.890,00"),
                  ("1", "Camarote Nº1 - Meia", "1.800,50", "1.800,50"),
                  ("3", "Camarote Nosso Camarote - Inteira", "999,90", "2.999,70")]
    sub = sum(i['unit'] * i['qty'] for i in multi_items)
    c_ = f"R$ {es._money(order1['total'])}" in h1 and f"R$ {es._money(sub)}" in h1 and abs(order1['total'] - (sub + order1['service_fee'])) < 0.01
    # insurance total check
    oi = dict(order1, with_insurance=1, insurance_amount=50.0, total=order1['total'] + 50.0)
    hi = es._build_html(oi)
    c_ = c_ and "Ingresso Seguro" in hi and f"R$ {es._money(oi['total'])}" in hi
    print("2a", a, "2b", b, "2c", c_)
    try:
        mid = await es.send_reservation_email(order1)
        print("2d msg id:", mid); d_ = bool(mid)
    except Exception as e:
        print("2d EXC", repr(e)); d_ = False
    res['2a'], res['2b'], res['2c'], res['2d'] = a, b, c_, d_
    # 3 legacy
    leg = dict(order1); leg.pop('items')
    leg.update(venue="Marquês de Sapucaí", session_label="Domingo 14/02", sector_name="Camarote X", qty=2)
    ok3 = True
    for variant in (leg, dict(leg, items=[]), dict(leg, items=None)):
        try:
            hh = es._build_html(variant)
            ok3 = ok3 and all(s in hh for s in ["Sess&atilde;o:", "Setor:", "Quantidade:", "Domingo 14/02", "Camarote X", "2 ingresso(s)"])
        except Exception as e:
            print("3 EXC", repr(e)); ok3 = False
    try:
        mid3 = await es.send_reservation_email(leg); print("3 legacy send id", mid3)
    except Exception as e:
        print("3 send EXC", repr(e))
    res[3] = ok3
    # 4
    h4 = es._build_html(order4)
    heads4 = re.findall(r'font-weight:700;color:#026CDF;margin:[^;]+;">([^<]+)</div>', h4)
    lines4 = re.findall(r'<strong>(\d+)x</strong>', h4)
    print("4 heads", heads4, lines4)
    try:
        mid4 = await es.send_reservation_email(order4); print("4 send id", mid4)
    except Exception as e:
        print("4 send EXC", repr(e)); mid4 = None
    res[4] = r2ok and len(heads4) == 1 and len(lines4) == 1 and bool(mid4) and "Sess&atilde;o:" not in h4
    print(res)
    print("created ids:", created)

asyncio.run(main())
