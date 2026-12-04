import sys
sys.path.insert(0,"/app/backend")
import email_service as es
from email_guard import _assert_safe_email
order = {
  "order_number":"12345678","event_title":"Rio Carnaval 2027","event_subtitle":"Magia",
  "venue":"Cidade do Rock — Rio","poster":"","session_label":"06/02/2027",
  "sector_name":"Camarote Allegria","qty":2,"subtotal":4280,"service_fee":642,
  "customer_name":"Teste QA","customer_email":"delivered@resend.dev",
  "billing":{"fullName":"Teste QA","cpf":"11111111111","email":"delivered@resend.dev"},
  "created_at":"2026-12-04T19:00:00+00:00",
}
html, atts = es._build_tickets_html(order)
import base64
assert len(atts)==2, len(atts)
for i,a in enumerate(atts,1):
    assert set(a.keys())=={"filename","content","content_id"}, a.keys()
    assert a["content"] and base64.b64decode(a["content"])[:8]==b"\x89PNG\r\n\x1a\n"
    print(a["filename"],a["content_id"],len(a["content"]))
assert "cid:qr_1" in html and "cid:qr_2" in html
assert "data:image/png" not in html
_assert_safe_email("subj", html)
print("FIX1A PASS")
