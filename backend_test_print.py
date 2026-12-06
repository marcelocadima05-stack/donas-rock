import requests, uuid, re
URL = [l.split('=',1)[1].strip() for l in open('/app/frontend/.env') if l.startswith('REACT_APP_BACKEND_URL')][0] + '/api'
p = dict(event_slug="donas-rock-sp", event_title="TEST_Donas Rock Sao Paulo", event_subtitle="Turnê", venue="Espaço Unimed, São Paulo",
 poster="https://example.com/p.jpg", session_label="Sáb, 10 Mai 2026 21:00", sector_name="Pista", qty=2, half=0,
 subtotal=450.0, service_fee=45.0, total=495.0, customer_name="TEST_Mariana Souza", customer_email="delivered@resend.dev")
r = requests.post(f"{URL}/orders", json=p, headers={"X-Guest-Id":"g_backendtest_"+uuid.uuid4().hex}); print(r.status_code, r.json()['id'])
t = r.json()['reservation_token']
v = requests.get(f"{URL}/reservations/{t}/tickets-view"); h = v.text
print(v.status_code, v.headers.get('content-type'), len(h))
print("1 ticketmaster present:", "ticketmaster" in h.lower(), "count", h.lower().count("ticketmaster"))
print("1 no ® :", "®" not in h, "&reg;" in h.lower(), "&#174;" in h, "&#xae;" in h.lower())
for m in re.finditer(r'.{80}ticketmaster.{60}', h, re.S|re.I): print("  ctx:", m.group(0).replace("\n"," ")[:200]); break
bar = re.search(r'<div id="dr-print-bar".*?</div>', h, re.S)
print("2 bar:", bool(bar))
print("2 onclick:", bool(bar and 'onclick="window.print()"' in bar.group(0)), "text:", bool(bar and "Imprimir ingressos" in bar.group(0)), "button:", bool(bar and "<button" in bar.group(0)))
print("2 style:", bool(re.search(r'<style>[^<]*@media print[^<]*#dr-print-bar[^<]*display:\s*none', h)))
print("2 bar before cards:", h.find("dr-print-bar") < h.find("Pagamento confirmado"))
print("3 QR img:", bool(re.search(r'<img[^>]+(qr|chart|data=|chl=)', h, re.I)), "title:", "Donas Rock" in h, "greeting:", "Pagamento confirmado!" in h, "info:", "Informações importantes" in h)
print("3 balance:", h.count("<table"), h.count("</table>"), h.count("<div"), h.count("</div>"), h.lower().count("<html"), h.lower().count("</html>"))
