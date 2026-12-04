import sys
sys.path.insert(0,'/app/backend')
from email_guard import _assert_safe_email as g
import email_service as es
def ok(s,h):
    g(s,h)
def bad(s,h):
    try: g(s,h)
    except ValueError as e: return str(e)
    raise AssertionError("not raised: "+h)
r=[]
ok("Seus ingressos",'<html><body><img src="data:image/png;base64,iVBORw0KGgo=" /><a href="https://example.com">x</a></body></html>'); r.append("1a ok")
r.append(bad("x",'<img src="data:text/html,<script>alert(1)</script>">'))
r.append(bad("x",'<img src="data:application/pdf;base64,abc">'))
r.append(bad("x",'<img src="http://foo/img.png">'))
ok("Seu ingresso","<p>Order id acvvb-123</p>"); r.append("2a ok")
r.append(bad("Seu ingresso","<p>Nunca compartilhe seu CVV</p>"))
r.append(bad("Pagamento","<p>confirm your card number</p>"))
assert es._format_sender("contato@foo.com")=="Ticketmaster Brasil <contato@foo.com>", es._format_sender("contato@foo.com")
assert es._format_sender("My Brand <m@b.com>")=="My Brand <m@b.com>"
assert es._format_sender("")==""
r.append("4 ok")
print("\n".join(r))
