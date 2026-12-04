"""
Email service for Donas Rio Carnaval 2027 / Ticketmaster clone.

Sends the booking-confirmation email through the user's Resend account.
Called fire-and-forget after an order is created; never blocks the request.
"""
from __future__ import annotations

import asyncio
import html
import logging
import os
from typing import Any, Dict, Optional
from urllib.parse import quote

import httpx

from email_guard import _assert_safe_email

logger = logging.getLogger(__name__)

RESEND_URL = "https://api.resend.com/emails"
BRAND_NAME = "Ticketmaster"
SENDER_DISPLAY_NAME = "Ticketmaster Brasil"


def _format_sender(sender: str) -> str:
    """Wrap the configured RESEND_FROM_EMAIL with the brand display name so the
    recipient sees "TICKETMASTER BRASIL" in the inbox (instead of the local part
    like "contato"). If the env var already includes a display name
    (e.g. "Foo <mail@bar.com>"), keep it as-is."""
    s = (sender or "").strip()
    if not s:
        return s
    # Already has a display name like "Name <addr>"
    if "<" in s and ">" in s:
        return s
    return f"{SENDER_DISPLAY_NAME} <{s}>"


def _money(value: Any) -> str:
    try:
        v = float(value or 0)
    except Exception:
        v = 0.0
    s = f"{v:,.2f}"
    # Convert to pt-BR format: 1,234.56 -> 1.234,56
    return s.replace(",", "_").replace(".", ",").replace("_", ".")


def _public_base_url() -> str:
    url = (os.environ.get("APP_PUBLIC_URL") or "").strip().rstrip("/")
    if not url:
        raise RuntimeError("APP_PUBLIC_URL is not set in the environment")
    return url


def _build_payment_url(token: str) -> str:
    return f"{_public_base_url()}/pagamento-cartao?token={quote(token, safe='')}"


def _build_html(order: Dict[str, Any], payment_url: str) -> str:
    customer_name = html.escape((order.get("customer_name") or "Cliente").strip())
    event_title = html.escape((order.get("event_title") or "").strip())
    event_subtitle = html.escape((order.get("event_subtitle") or "").strip())
    venue = html.escape((order.get("venue") or "").strip())
    session_label = html.escape((order.get("session_label") or "").strip())
    sector_name = html.escape((order.get("sector_name") or "").strip())
    qty = int(order.get("qty") or 0)
    subtotal = _money(order.get("subtotal"))
    service_fee = _money(order.get("service_fee"))
    insurance_amount = _money(order.get("insurance_amount"))
    total = _money(order.get("total"))
    order_number = html.escape(str(order.get("order_number") or ""))

    billing = order.get("billing") or {}
    billing_parts = []
    name_line = (
        (billing.get("firstName") or "") + " " + (billing.get("lastName") or "")
    ).strip()
    if name_line:
        billing_parts.append(name_line.upper())
    street = (billing.get("street") or "").strip()
    number = (billing.get("number") or "").strip()
    if street or number:
        billing_parts.append(f"{street}, {number}".strip(", "))
    neighborhood = (billing.get("neighborhood") or "").strip()
    city = (billing.get("city") or "").strip()
    province = (billing.get("province") or "").strip()
    cep = (billing.get("zipcode") or "").strip()
    local_line_parts = [p for p in (neighborhood, f"{city}/{province}" if city and province else city or province) if p]
    if local_line_parts:
        billing_parts.append(" · ".join(local_line_parts))
    if cep:
        billing_parts.append(f"CEP: {cep}")
    billing_html = "<br>".join(html.escape(p) for p in billing_parts) or "&mdash;"

    insurance_row = ""
    if (order.get("with_insurance") or 0) and float(order.get("insurance_amount") or 0) > 0:
        insurance_row = (
            '<tr>'
            '<td style="padding:10px 0;color:#1f2a44;font-size:14px;">Ingresso Seguro</td>'
            f'<td style="padding:10px 0;color:#1f2a44;font-size:14px;text-align:right;">R$ {insurance_amount}</td>'
            '</tr>'
        )

    service_row = ""
    if float(order.get("service_fee") or 0) > 0:
        service_row = (
            '<tr>'
            '<td style="padding:10px 0;color:#1f2a44;font-size:14px;">Taxa de servi&ccedil;o</td>'
            f'<td style="padding:10px 0;color:#1f2a44;font-size:14px;text-align:right;">R$ {service_fee}</td>'
            '</tr>'
        )

    safe_url = html.escape(payment_url, quote=True)
    plain_url = html.escape(payment_url)

    return f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<title>Sua reserva — {BRAND_NAME}</title>
</head>
<body style="margin:0;padding:0;background:#eef1f6;font-family:Arial,Helvetica,sans-serif;color:#1f2a44;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background:#eef1f6;padding:28px 0;">
  <tr><td align="center">
    <table role="presentation" width="640" cellpadding="0" cellspacing="0" border="0" style="max-width:640px;width:100%;background:#ffffff;border-radius:10px;overflow:hidden;box-shadow:0 8px 24px rgba(10,71,225,0.08);">
      <!-- Header -->
      <tr><td style="background:#026CDF;padding:28px 32px;color:#ffffff;">
        <div style="font-family:Arial,Helvetica,sans-serif;font-size:26px;font-weight:700;letter-spacing:0.3px;">{BRAND_NAME}</div>
        <div style="font-size:14px;opacity:0.92;margin-top:4px;">Sua reserva foi registrada</div>
      </td></tr>

      <!-- Greeting -->
      <tr><td style="padding:28px 32px 10px;">
        <p style="margin:0 0 10px;font-size:18px;font-weight:600;color:#1f2a44;">Ol&aacute;, {customer_name}!</p>
        <p style="margin:0 0 16px;font-size:14px;line-height:1.55;color:#4b5a7a;">
          Recebemos o seu pedido. Abaixo est&atilde;o os detalhes dos ingressos selecionados.
          <strong style="color:#1f2a44;">Esta reserva ainda n&atilde;o est&aacute; confirmada</strong> &mdash; para garantir o seu lugar, finalize o pagamento o quanto antes.
        </p>
      </td></tr>

      <!-- Reservation banner -->
      <tr><td style="padding:0 32px;">
        <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background:#FFF4E5;border:1px solid #F5C58C;border-radius:8px;">
          <tr><td style="padding:14px 18px;font-size:13px;color:#8A5A1E;line-height:1.5;">
            <strong>Aten&ccedil;&atilde;o:</strong> seus ingressos s&oacute; ser&atilde;o emitidos ap&oacute;s a confirma&ccedil;&atilde;o do pagamento.
            Enquanto o pagamento n&atilde;o for realizado, a disponibilidade e o valor dos ingressos podem mudar.
          </td></tr>
        </table>
      </td></tr>

      <!-- Order details -->
      <tr><td style="padding:24px 32px 6px;">
        <div style="font-size:12px;color:#8a96ad;text-transform:uppercase;letter-spacing:1px;">N&uacute;mero do pedido</div>
        <div style="font-size:18px;font-weight:700;color:#1f2a44;margin-top:4px;">#{order_number}</div>
      </td></tr>

      <tr><td style="padding:14px 32px 0;">
        <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="border-top:2px solid #026CDF;">
          <tr><td style="padding:14px 0;">
            <div style="font-size:17px;font-weight:700;color:#026CDF;">{event_title}</div>
            <div style="font-size:13px;color:#4b5a7a;margin-top:2px;">{event_subtitle}</div>
            <div style="font-size:13px;color:#4b5a7a;margin-top:2px;">{venue}</div>
          </td></tr>
          <tr><td style="padding:4px 0 14px;border-bottom:1px solid #e5e9f1;">
            <div style="font-size:13px;color:#1f2a44;"><strong>Sess&atilde;o:</strong> {session_label}</div>
            <div style="font-size:13px;color:#1f2a44;margin-top:2px;"><strong>Setor:</strong> {sector_name}</div>
            <div style="font-size:13px;color:#1f2a44;margin-top:2px;"><strong>Quantidade:</strong> {qty} ingresso(s)</div>
          </td></tr>
        </table>
      </td></tr>

      <!-- Price breakdown -->
      <tr><td style="padding:16px 32px 0;">
        <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
          <tr>
            <td style="padding:10px 0;color:#1f2a44;font-size:14px;">Ingressos ({qty})</td>
            <td style="padding:10px 0;color:#1f2a44;font-size:14px;text-align:right;">R$ {subtotal}</td>
          </tr>
          {service_row}
          {insurance_row}
          <tr>
            <td style="padding:14px 0 6px;border-top:1px solid #e5e9f1;color:#1f2a44;font-size:16px;font-weight:700;">Total</td>
            <td style="padding:14px 0 6px;border-top:1px solid #e5e9f1;color:#026CDF;font-size:18px;font-weight:700;text-align:right;">R$ {total}</td>
          </tr>
        </table>
      </td></tr>

      <!-- Address -->
      <tr><td style="padding:22px 32px 0;">
        <div style="font-size:12px;color:#8a96ad;text-transform:uppercase;letter-spacing:1px;margin-bottom:8px;">Endere&ccedil;o de cobran&ccedil;a</div>
        <div style="font-size:13px;color:#1f2a44;line-height:1.55;">{billing_html}</div>
      </td></tr>

      <!-- CTA -->
      <tr><td style="padding:28px 32px 10px;" align="center">
        <table role="presentation" cellpadding="0" cellspacing="0" border="0" style="margin:0 auto;">
          <tr><td align="center" bgcolor="#026CDF" style="border-radius:6px;">
            <a href="{safe_url}" style="display:inline-block;padding:16px 34px;color:#ffffff;text-decoration:none;font-weight:700;font-size:15px;font-family:Arial,Helvetica,sans-serif;letter-spacing:0.3px;">Pagar reserva</a>
          </td></tr>
        </table>
      </td></tr>

      <!-- Footer -->
      <tr><td style="padding:24px 32px 28px;background:#f6f8fc;border-top:1px solid #e5e9f1;">
        <p style="margin:0;font-size:12px;color:#8a96ad;line-height:1.6;">
          Este e-mail foi enviado por <strong>{BRAND_NAME}</strong> porque voc&ecirc; iniciou uma compra no nosso site.
          Em caso d&uacute;vidas, responda este e-mail.
        </p>
      </td></tr>
    </table>
  </td></tr>
</table>
</body>
</html>"""


def _build_text(order: Dict[str, Any], payment_url: str) -> str:
    name = (order.get("customer_name") or "Cliente").strip()
    return (
        f"Olá, {name}!\n\n"
        f"Recebemos sua reserva #{order.get('order_number','')} ({order.get('event_title','')}).\n"
        f"Total: R$ {_money(order.get('total'))}.\n\n"
        "Esta reserva só será confirmada após o pagamento.\n"
        f"Pagar reserva: {payment_url}\n"
    )


async def send_reservation_email(order: Dict[str, Any]) -> Optional[str]:
    """
    Sends the booking-confirmation email. Returns the Resend message id on
    success, or None if the email was skipped (no address). Raises RuntimeError
    on provider failures so the caller can log but never block the HTTP path.
    """
    customer_email = (order.get("customer_email") or "").strip()
    if not customer_email:
        return None

    token = order.get("reservation_token")
    if not token:
        raise RuntimeError("reservation_token missing on order")

    api_key = os.environ.get("RESEND_API_KEY")
    sender = os.environ.get("RESEND_FROM_EMAIL")
    if not api_key or not sender:
        raise RuntimeError("RESEND_API_KEY and RESEND_FROM_EMAIL must be set")

    payment_url = _build_payment_url(token)
    subject = f"Sua reserva #{order.get('order_number','')} — pagamento pendente"
    html_body = _build_html(order, payment_url)
    text_body = _build_text(order, payment_url)

    # G2/G3 guard on structure and link hygiene.
    _assert_safe_email(subject, html_body)

    payload = {
        "from": _format_sender(sender),
        "to": [customer_email],
        "subject": subject,
        "html": html_body,
        "text": text_body,
    }
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "Idempotency-Key": f"reservation/{order.get('id') or order.get('reservation_token')}",
    }

    async with httpx.AsyncClient(timeout=httpx.Timeout(10.0, connect=5.0)) as client:
        response = None
        for attempt in range(3):
            response = await client.post(RESEND_URL, headers=headers, json=payload)
            if response.status_code != 429:
                break
            delay = float(response.headers.get("retry-after", 2 ** attempt))
            await asyncio.sleep(min(delay, 10))

    if response is None:
        raise RuntimeError("Resend: no response")

    if response.status_code >= 400:
        # Never log the API key. Truncate provider body.
        raise RuntimeError(
            f"Resend send failed: HTTP {response.status_code}: {response.text[:400]}"
        )
    try:
        data = response.json()
        return data.get("id")
    except Exception:
        return None


def _build_reminder_html(order: Dict[str, Any], payment_url: str) -> str:
    customer_name = html.escape((order.get("customer_name") or "Cliente").strip())
    event_title = html.escape((order.get("event_title") or "").strip())
    event_subtitle = html.escape((order.get("event_subtitle") or "").strip())
    session_label = html.escape((order.get("session_label") or "").strip())
    sector_name = html.escape((order.get("sector_name") or "").strip())
    qty = int(order.get("qty") or 0)
    total = _money(order.get("total"))
    order_number = html.escape(str(order.get("order_number") or ""))

    event_line = event_title
    if event_subtitle:
        event_line = f"{event_title} &mdash; {event_subtitle}"

    session_block = ""
    if session_label or sector_name or qty:
        detail_parts = []
        if session_label:
            detail_parts.append(session_label)
        if sector_name:
            detail_parts.append(sector_name)
        if qty:
            detail_parts.append(f"{qty} ingresso(s)")
        session_block = f'<p style="margin:0 0 8px 0;color:#1f2a44;font-size:14px;">{" &middot; ".join(detail_parts)}</p>'

    return f"""<!doctype html>
<html lang="pt-BR">
<head><meta charset="utf-8"><title>Lembrete de pagamento</title></head>
<body style="margin:0;padding:0;background:#f1f3f8;font-family:Helvetica,Arial,sans-serif;color:#1f2a44;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#f1f3f8;padding:24px 0;">
<tr><td align="center">
<table role="presentation" width="600" cellpadding="0" cellspacing="0" style="max-width:600px;background:#fff;border-radius:12px;overflow:hidden;">
<tr><td style="background:#024DDF;padding:24px;text-align:center;">
<h1 style="margin:0;font-size:22px;color:#fff;font-weight:700;">Lembrete de pagamento</h1>
<p style="margin:6px 0 0 0;color:#dbe7ff;font-size:13px;">{BRAND_NAME}</p>
</td></tr>
<tr><td style="padding:28px 24px 8px 24px;">
<p style="margin:0 0 14px 0;font-size:16px;color:#1f2a44;">Ol&aacute;, <strong>{customer_name}</strong>!</p>
<p style="margin:0 0 14px 0;font-size:15px;color:#1f2a44;line-height:1.5;">
Notamos que sua reserva <strong>#{order_number}</strong> ainda est&aacute; com <strong>pagamento pendente</strong>.
Para garantir seus ingressos, finalize o pagamento o quanto antes &mdash; vagas s&atilde;o limitadas.
</p>
<div style="background:#f8fafc;border:1px solid #e5e7eb;border-radius:10px;padding:16px;margin:16px 0;">
<p style="margin:0 0 6px 0;color:#024DDF;font-size:15px;font-weight:700;">{event_line}</p>
{session_block}
<p style="margin:0;color:#1f2a44;font-size:18px;font-weight:700;">Total: R$ {total}</p>
</div>
<p style="margin:16px 0 20px 0;font-size:15px;color:#1f2a44;line-height:1.5;">
Clique no bot&atilde;o abaixo para abrir sua reserva e finalizar o pagamento em poucos cliques:
</p>
<p style="text-align:center;margin:24px 0;">
<a href="{payment_url}" style="display:inline-block;background:#024DDF;color:#ffffff;text-decoration:none;font-weight:700;padding:14px 32px;border-radius:8px;font-size:15px;">Pagar agora</a>
</p>
<p style="margin:16px 0 0 0;font-size:12px;color:#6b7280;line-height:1.5;">
Caso j&aacute; tenha efetuado o pagamento, por favor desconsidere este e-mail. Este &eacute; um lembrete autom&aacute;tico.
</p>
</td></tr>
<tr><td style="padding:16px 24px 24px 24px;text-align:center;border-top:1px solid #f1f3f8;">
<p style="margin:0;color:#6b7280;font-size:12px;">&copy; {BRAND_NAME}</p>
</td></tr>
</table>
</td></tr>
</table>
</body>
</html>"""


def _build_reminder_text(order: Dict[str, Any], payment_url: str) -> str:
    name = (order.get("customer_name") or "Cliente").strip()
    return (
        f"Olá, {name}!\n\n"
        f"Sua reserva #{order.get('order_number','')} ({order.get('event_title','')}) "
        f"ainda está com pagamento pendente.\n"
        f"Total: R$ {_money(order.get('total'))}.\n\n"
        f"Para finalizar, acesse: {payment_url}\n\n"
        "Se já pagou, desconsidere este lembrete.\n"
    )


async def send_payment_reminder_email(order: Dict[str, Any]) -> Optional[str]:
    """
    Sends the payment-reminder email for a pending order. Returns the Resend
    message id on success, or None if the email was skipped (no address).
    Raises RuntimeError on provider failures so the caller can log.
    """
    customer_email = (order.get("customer_email") or "").strip()
    if not customer_email:
        return None

    token = order.get("reservation_token")
    if not token:
        raise RuntimeError("reservation_token missing on order")

    api_key = os.environ.get("RESEND_API_KEY")
    sender = os.environ.get("RESEND_FROM_EMAIL")
    if not api_key or not sender:
        raise RuntimeError("RESEND_API_KEY and RESEND_FROM_EMAIL must be set")

    payment_url = _build_payment_url(token)
    subject = f"Lembrete: finalize o pagamento do pedido #{order.get('order_number','')}"
    html_body = _build_reminder_html(order, payment_url)
    text_body = _build_reminder_text(order, payment_url)

    _assert_safe_email(subject, html_body)

    import time as _t
    payload = {
        "from": _format_sender(sender),
        "to": [customer_email],
        "subject": subject,
        "html": html_body,
        "text": text_body,
    }
    # Use a time-based idempotency key so each manual reminder is deduped per
    # minute (keeps Resend happy if the admin double-clicks) but still allows
    # multiple reminders over time.
    stamp = int(_t.time() // 60)
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "Idempotency-Key": f"reminder/{order.get('id') or token}/{stamp}",
    }

    async with httpx.AsyncClient(timeout=httpx.Timeout(10.0, connect=5.0)) as client:
        response = None
        for attempt in range(3):
            response = await client.post(RESEND_URL, headers=headers, json=payload)
            if response.status_code != 429:
                break
            delay = float(response.headers.get("retry-after", 2 ** attempt))
            await asyncio.sleep(min(delay, 10))

    if response is None:
        raise RuntimeError("Resend: no response")

    if response.status_code >= 400:
        raise RuntimeError(
            f"Resend send failed: HTTP {response.status_code}: {response.text[:400]}"
        )
    try:
        return response.json().get("id")
    except Exception:
        return None


# ============================================================================
# TICKET / VOUCHER EMAIL — sent ~4 minutes after the buyer lands on /pix
# ============================================================================

import base64
import random
import string
from io import BytesIO
from datetime import datetime, timezone, timedelta

try:
    import qrcode
except Exception:  # pragma: no cover
    qrcode = None


RESPONSIBLE_SELLER = "TICKETMASTER BRASIL LTDA"
RESPONSIBLE_CNPJ = "42.789.521/0001-10"
PRODUCER_NAME = "Planeta Entretenimento LTDA"
PRODUCER_CNPJ = "11.942.138/0001-26"
AGE_RATING_LINE = "16 anos desacompanhados. 10 a 15 anos com os pais ou responsáveis."
AGE_RATING_LABEL = "16 ANOS"


def _random_locator() -> str:
    """Ex: '1316315 | 708638'."""
    a = random.randint(1000000, 9999999)
    b = random.randint(100000, 999999)
    return f"{a} | {b}"


def _random_ticket_code() -> str:
    """Opaque short code — 22 chars, mixed case + digits (nSa3GCIBROqmfc6gd8a0sE)."""
    alphabet = string.ascii_letters + string.digits
    return "".join(random.choice(alphabet) for _ in range(22))


def _qr_png_data_uri(text: str) -> str:
    """Return a data: URI with a PNG QR code, or empty string on failure."""
    if qrcode is None:
        return ""
    try:
        img = qrcode.make(text, box_size=6, border=2)
        buf = BytesIO()
        img.save(buf, format="PNG")
        b64 = base64.b64encode(buf.getvalue()).decode("ascii")
        return f"data:image/png;base64,{b64}"
    except Exception:
        return ""


def _qr_png_base64(text: str) -> str:
    """Return the raw base64 PNG of a QR code (no 'data:' prefix),
    for use as an email attachment with a Content-ID (cid:) reference."""
    if qrcode is None:
        return ""
    try:
        img = qrcode.make(text, box_size=6, border=2)
        buf = BytesIO()
        img.save(buf, format="PNG")
        return base64.b64encode(buf.getvalue()).decode("ascii")
    except Exception:
        return ""


def _fmt_date_pt(dt: datetime) -> str:
    months = [
        "janeiro", "fevereiro", "março", "abril", "maio", "junho",
        "julho", "agosto", "setembro", "outubro", "novembro", "dezembro",
    ]
    return f"{dt.day:02d} de {months[dt.month-1]} de {dt.year} às {dt.hour:02d}:{dt.minute:02d}"


def _parse_event_datetime(order: Dict[str, Any]) -> Optional[datetime]:
    """Try to extract a real datetime from order.session_label.
    Examples we support: '15/02/2027 às 20:00', '15/02/2027 20:00', '15/02/2027'.
    """
    import re
    s = (order.get("session_label") or "").strip()
    if not s:
        return None
    m = re.search(r"(\d{1,2})[/\.-](\d{1,2})[/\.-](\d{2,4})(?:[^0-9]+(\d{1,2}):(\d{2}))?", s)
    if not m:
        return None
    day, month, year = int(m.group(1)), int(m.group(2)), int(m.group(3))
    if year < 100:
        year += 2000
    hh = int(m.group(4)) if m.group(4) else 20
    mm = int(m.group(5)) if m.group(5) else 0
    try:
        return datetime(year, month, day, hh, mm)
    except Exception:
        return None


def _cpf_from_billing(billing: Dict[str, Any]) -> str:
    cpf = (billing.get("cpf") or billing.get("document") or billing.get("fiscalId") or "").strip()
    return cpf or "—"


def _full_name_from_billing(billing: Dict[str, Any], fallback: str) -> str:
    full = (billing.get("fullName") or "").strip()
    if full:
        return full
    name = ((billing.get("firstName") or "") + " " + (billing.get("lastName") or "")).strip()
    return name or fallback or "—"


def _address_line(billing: Dict[str, Any]) -> str:
    parts = []
    street = (billing.get("street") or "").strip()
    number = (billing.get("number") or "").strip()
    if street or number:
        parts.append(f"{street}, {number}".strip(", "))
    neighborhood = (billing.get("neighborhood") or "").strip()
    city = (billing.get("city") or "").strip()
    state = (billing.get("province") or billing.get("state") or "").strip()
    cep = (billing.get("zipcode") or billing.get("cep") or "").strip()
    local = []
    if neighborhood:
        local.append(neighborhood)
    if city and state:
        local.append(f"{city} - {state}")
    elif city:
        local.append(city)
    elif state:
        local.append(state)
    if cep:
        local.append(cep)
    if local:
        parts.append(", ".join(local))
    return " · ".join(parts) or "—"


def _build_ticket_card_html(
    *,
    index: int,
    total: int,
    event_title: str,
    event_datetime_str: str,
    doors_str: str,
    venue_name: str,
    address_line: str,
    sector: str,
    ticket_type: str,
    buyer_name: str,
    buyer_cpf: str,
    holder_name: str,
    holder_cpf: str,
    unit_price_str: str,
    service_fee_str: str,
    purchase_date_str: str,
    locator: str,
    ticket_code: str,
    qr_data_uri: str,
    poster_url: str,
    qr_src: Optional[str] = None,
) -> str:
    """Render ONE ticket card as inline HTML table, Ticketmaster-style.
    `qr_src` wins when provided (e.g. 'cid:qr_0' for an attached PNG). Falls
    back to `qr_data_uri` for callers that still embed the QR as a data URI."""
    poster_block = (
        f'<img src="{html.escape(poster_url)}" alt="" width="220" height="150" '
        f'style="display:block;width:220px;height:150px;object-fit:cover;border-radius:6px;border:0;">'
        if poster_url else ""
    )
    src = qr_src or qr_data_uri
    qr_img = (
        f'<img src="{html.escape(src) if qr_src else src}" alt="QR Code" width="140" height="140" '
        f'style="display:block;width:140px;height:140px;border:1px solid #e5e9f1;background:#fff;">'
        if src else
        '<div style="width:140px;height:140px;background:#f2f4f8;border:1px solid #e5e9f1;"></div>'
    )

    return f"""
<table role="presentation" width="720" cellpadding="0" cellspacing="0" border="0"
  style="max-width:720px;width:100%;background:#ffffff;border:1px solid #e5e9f1;border-radius:8px;overflow:hidden;margin:0 auto 22px;font-family:Arial,Helvetica,sans-serif;color:#1f2a44;">
  <!-- Logo bar -->
  <tr><td style="padding:18px 22px 6px;" valign="top">
    <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
      <tr>
        <td style="font-size:26px;font-weight:900;color:#0a47e1;letter-spacing:-0.5px;font-family:Arial,Helvetica,sans-serif;">
          ticketmaster<span style="color:#0a47e1;">®</span>
        </td>
        <td align="right" style="font-size:12px;color:#8a96ad;">{index}/{total}</td>
      </tr>
    </table>
  </td></tr>

  <!-- Main row: poster + event info -->
  <tr><td style="padding:10px 22px 14px;" valign="top">
    <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
      <tr>
        <td width="240" valign="top" style="padding-right:18px;width:240px;">
          {poster_block}
        </td>
        <td valign="top" style="font-size:14px;color:#1f2a44;line-height:1.45;">
          <div style="font-size:19px;font-weight:800;color:#1f2a44;margin:0 0 4px;">{html.escape(event_title)}</div>
          <div style="font-size:14px;color:#1f2a44;margin:0 0 10px;">{html.escape(event_datetime_str)}</div>
          <div style="font-size:12px;color:#5a6480;margin:0 0 2px;font-weight:700;">Local:</div>
          <div style="font-size:12px;color:#1f2a44;margin:0 0 12px;">{html.escape(venue_name)}<br>{html.escape(address_line)}</div>
          <div style="font-size:12px;color:#5a6480;font-weight:700;">Setor:</div>
          <div style="font-size:14px;color:#1f2a44;margin:0 0 10px;">{html.escape(sector)}</div>
          <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
            <tr>
              <td style="font-size:12px;color:#5a6480;font-weight:700;padding-right:12px;">Tipo de ingresso:</td>
              <td style="font-size:12px;color:#5a6480;font-weight:700;">Horário de abertura:</td>
            </tr>
            <tr>
              <td style="font-size:14px;color:#1f2a44;padding-top:2px;padding-right:12px;">{html.escape(ticket_type)}</td>
              <td style="font-size:14px;color:#1f2a44;padding-top:2px;">{html.escape(doors_str)}</td>
            </tr>
          </table>
        </td>
      </tr>
    </table>
  </td></tr>

  <!-- QR + buyer/holder -->
  <tr><td style="padding:14px 22px;border-top:1px solid #e5e9f1;" valign="top">
    <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
      <tr>
        <td width="170" align="center" valign="top" style="width:170px;padding-right:20px;">
          {qr_img}
          <div style="font-family:'Courier New',monospace;font-size:12px;color:#1f2a44;margin-top:8px;word-break:break-all;">{html.escape(ticket_code)}</div>
          <div style="font-size:11px;color:#5a6480;margin-top:10px;font-weight:700;">Localizador da venda:</div>
          <div style="font-size:13px;color:#1f2a44;font-weight:700;margin-top:2px;">{html.escape(locator)}</div>
          <div style="font-size:10px;color:#8a96ad;margin-top:6px;">Ingresso válido como documento fiscal</div>
        </td>
        <td valign="top" style="font-size:13px;color:#1f2a44;line-height:1.5;">
          <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
            <tr>
              <td style="padding:0 10px 10px 0;width:50%;" valign="top">
                <div style="font-size:12px;color:#5a6480;font-weight:700;">Dados do Comprador:</div>
                <div style="font-size:13px;color:#1f2a44;">{html.escape(buyer_name)}</div>
                <div style="font-size:13px;color:#1f2a44;">{html.escape(buyer_cpf)}</div>
              </td>
              <td style="padding:0 0 10px 0;width:50%;" valign="top">
                <table role="presentation" cellpadding="0" cellspacing="0" border="0">
                  <tr>
                    <td style="padding-right:18px;" valign="top">
                      <div style="font-size:12px;color:#5a6480;font-weight:700;">Valor do ingresso:</div>
                      <div style="font-size:13px;color:#1f2a44;">R$ {unit_price_str}</div>
                    </td>
                    <td valign="top">
                      <div style="font-size:12px;color:#5a6480;font-weight:700;">Taxa de conveniência:</div>
                      <div style="font-size:13px;color:#1f2a44;">R$ {service_fee_str}</div>
                    </td>
                  </tr>
                </table>
              </td>
            </tr>
            <tr>
              <td style="padding:10px 10px 0 0;border-top:1px solid #e5e9f1;" valign="top">
                <div style="font-size:12px;color:#5a6480;font-weight:700;">Dados do Portador:</div>
                <div style="font-size:13px;color:#1f2a44;">{html.escape(holder_name)}</div>
                <div style="font-size:13px;color:#1f2a44;">{html.escape(holder_cpf)}</div>
              </td>
              <td style="padding:10px 0 0 0;border-top:1px solid #e5e9f1;" valign="top">
                <div style="font-size:12px;color:#5a6480;font-weight:700;">Dados da venda:</div>
                <div style="font-size:13px;color:#1f2a44;"><b>Canal:</b> Site</div>
                <div style="font-size:13px;color:#1f2a44;"><b>Data da compra:</b> {html.escape(purchase_date_str)}</div>
              </td>
            </tr>
            <tr>
              <td colspan="2" style="padding:12px 0 0;" valign="top">
                <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
                  <tr>
                    <td style="padding-right:18px;" valign="top" width="50%">
                      <div style="font-size:12px;color:#5a6480;font-weight:700;">Responsável pela venda:</div>
                      <div style="font-size:11px;color:#1f2a44;"><b>Nome:</b> {RESPONSIBLE_SELLER}</div>
                      <div style="font-size:11px;color:#1f2a44;"><b>CNPJ:</b> {RESPONSIBLE_CNPJ}</div>
                    </td>
                    <td valign="top" width="50%">
                      <div style="font-size:12px;color:#5a6480;font-weight:700;">Informações do produtor:</div>
                      <div style="font-size:11px;color:#1f2a44;"><b>Nome:</b> {PRODUCER_NAME}</div>
                      <div style="font-size:11px;color:#1f2a44;"><b>CNPJ:</b> {PRODUCER_CNPJ}</div>
                    </td>
                  </tr>
                </table>
              </td>
            </tr>
          </table>
        </td>
      </tr>
    </table>
  </td></tr>

  <!-- Age rating strip -->
  <tr><td style="padding:12px 22px 18px;border-top:1px solid #e5e9f1;background:#fafbfd;">
    <table role="presentation" cellpadding="0" cellspacing="0" border="0">
      <tr>
        <td width="48" valign="middle" style="width:48px;padding-right:12px;">
          <div style="width:40px;height:40px;background:#17a4e0;color:#fff;font-weight:900;font-size:14px;text-align:center;line-height:40px;border-radius:4px;">16</div>
        </td>
        <td valign="middle" style="font-size:12px;color:#1f2a44;line-height:1.5;">
          <div style="font-weight:700;">{AGE_RATING_LABEL}</div>
          <div>{AGE_RATING_LINE}</div>
        </td>
      </tr>
    </table>
  </td></tr>
</table>
"""


def _build_tickets_html(order: Dict[str, Any]) -> tuple:
    """Build the ticket email HTML plus the list of QR attachments (one per
    ticket). Each attachment is `{filename, content, content_id}` where
    `content` is a raw base64 PNG. The HTML references them via `cid:qr_{i}`,
    which Gmail/Outlook/Apple Mail render inline from the attached parts."""
    customer_name = (order.get("customer_name") or "").strip() or "Cliente"
    event_title = (order.get("event_title") or "").strip() or "Evento"
    qty = max(1, int(order.get("qty") or 1))
    sector = (order.get("sector_name") or "CAMAROTE").strip() or "CAMAROTE"
    session_label = (order.get("session_label") or "").strip()
    venue = (order.get("venue") or "").strip() or "—"
    poster = (order.get("poster") or "").strip()

    # Event datetime + doors (1h before)
    evt_dt = _parse_event_datetime(order)
    if evt_dt:
        event_datetime_str = _fmt_date_pt(evt_dt)
        doors_dt = evt_dt - timedelta(hours=1)
        doors_str = f"{doors_dt.hour:02d}:{doors_dt.minute:02d}"
    else:
        event_datetime_str = session_label or "—"
        doors_str = "—"

    billing = order.get("billing") or {}
    buyer_name = _full_name_from_billing(billing, customer_name).upper() or customer_name.upper()
    buyer_cpf = _cpf_from_billing(billing)
    address_line = _address_line(billing)
    # For MVP, holder = buyer. Could be split later if the UI collects per-ticket holders.
    holder_name = buyer_name
    holder_cpf = buyer_cpf

    subtotal = float(order.get("subtotal") or 0)
    service_fee = float(order.get("service_fee") or 0)
    unit_price = subtotal / qty if qty else subtotal
    unit_fee = service_fee / qty if qty else service_fee
    unit_price_str = _money(unit_price)
    service_fee_str = _money(unit_fee)

    created_iso = order.get("created_at") or datetime.now(timezone.utc).isoformat()
    try:
        created_dt = datetime.fromisoformat(created_iso.replace("Z", "+00:00"))
    except Exception:
        created_dt = datetime.now(timezone.utc)
    purchase_date_str = created_dt.strftime("%d/%m/%Y")

    poster_url = poster if poster.startswith("http") else ""

    cards_html = []
    attachments: list = []
    for i in range(1, qty + 1):
        locator = _random_locator()
        ticket_code = _random_ticket_code()
        qr_b64 = _qr_png_base64(ticket_code)
        cid = f"qr_{i}"
        if qr_b64:
            attachments.append({
                "filename": f"qr_{i}.png",
                "content": qr_b64,
                "content_id": cid,
            })
            qr_src = f"cid:{cid}"
        else:
            qr_src = ""
        cards_html.append(_build_ticket_card_html(
            index=i, total=qty,
            event_title=event_title,
            event_datetime_str=event_datetime_str,
            doors_str=doors_str,
            venue_name=venue,
            address_line=address_line,
            sector=sector,
            ticket_type="Solidário",
            buyer_name=buyer_name,
            buyer_cpf=buyer_cpf,
            holder_name=holder_name,
            holder_cpf=holder_cpf,
            unit_price_str=unit_price_str,
            service_fee_str=service_fee_str,
            purchase_date_str=purchase_date_str,
            locator=locator,
            ticket_code=ticket_code,
            qr_data_uri="",
            poster_url=poster_url,
            qr_src=qr_src,
        ))

    info_block = f"""
<table role="presentation" width="720" cellpadding="0" cellspacing="0" border="0"
  style="max-width:720px;width:100%;margin:0 auto 24px;font-family:Arial,Helvetica,sans-serif;color:#1f2a44;">
  <tr><td style="padding:10px 22px;">
    <div style="font-size:16px;font-weight:800;color:#1f2a44;margin:0 0 10px;">Informações importantes</div>
    <div style="font-size:12px;color:#4b5a7a;line-height:1.55;">
      A não utilização do bilhete não dá direito à troca ou reembolso.<br>
      Classificação etária indicativa: 16 Anos.<br>
      Ao comparecer ao evento, você autoriza e cede o uso gratuito de sua imagem, nome e voz, sem limitação, sem que caracterize uso indevido de imagem e sem que deste uso decorra qualquer ônus e/ou indenização.<br>
      Caso esse evento requeira alvarás específicos, consulte em www.ticketmaster.com.br/alvaras e acompanhe as atualizações de expedição.<br>
      O uso abusivo de álcool é prejudicial à saúde e o consumo de drogas é crime.<br>
      Ao adquirir esse ingresso, você está concordando com os Termos de Uso e Política de Privacidade, dispostos no ato da transferência.
    </div>
  </td></tr>
</table>
"""

    greeting = f"""
<table role="presentation" width="720" cellpadding="0" cellspacing="0" border="0"
  style="max-width:720px;width:100%;margin:0 auto 18px;font-family:Arial,Helvetica,sans-serif;color:#1f2a44;">
  <tr><td style="padding:20px 22px 4px;">
    <div style="font-size:22px;font-weight:800;color:#0a47e1;margin:0 0 6px;">Pagamento confirmado! 🎉</div>
    <div style="font-size:14px;color:#4b5a7a;line-height:1.55;">
      Olá, <b>{html.escape(customer_name)}</b>! Aqui {'estão seus ingressos' if qty > 1 else 'está seu ingresso'} para <b>{html.escape(event_title)}</b>.<br>
      Apresente o QR Code na entrada do evento. Guarde este e-mail — ele vale como seu ingresso digital.
    </div>
  </td></tr>
</table>
"""

    html_doc = f"""<!doctype html>
<html lang="pt-BR">
<head><meta charset="utf-8"><title>Seus ingressos — {BRAND_NAME}</title></head>
<body style="margin:0;padding:0;background:#eef1f6;font-family:Arial,Helvetica,sans-serif;color:#1f2a44;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background:#eef1f6;padding:24px 0;">
  <tr><td align="center">
    {greeting}
    {''.join(cards_html)}
    {info_block}
  </td></tr>
</table>
</body></html>"""
    return html_doc, attachments


def _build_tickets_text(order: Dict[str, Any]) -> str:
    qty = int(order.get("qty") or 1)
    name = (order.get("customer_name") or "Cliente").strip()
    evt = (order.get("event_title") or "").strip()
    return (
        f"Olá, {name}!\n\n"
        f"Pagamento confirmado para {evt}. Em anexo, {qty} ingresso(s) com QR Code.\n"
        f"Apresente o QR Code na entrada do evento.\n\n"
        f"Qualquer dúvida, responda este e-mail.\n— {BRAND_NAME}"
    )


async def send_ticket_email(order: Dict[str, Any]) -> Optional[str]:
    """Sends the ticket/voucher email with one card per purchased ticket.
    Returns Resend message id, or None if skipped."""
    customer_email = (order.get("customer_email") or "").strip()
    if not customer_email:
        return None

    api_key = os.environ.get("RESEND_API_KEY")
    sender = os.environ.get("RESEND_FROM_EMAIL")
    if not api_key or not sender:
        raise RuntimeError("RESEND_API_KEY and RESEND_FROM_EMAIL must be set")

    subject = f"🎟️ Seus ingressos — {order.get('event_title','') or BRAND_NAME} (#{order.get('order_number','')})"
    html_body, attachments = _build_tickets_html(order)
    text_body = _build_tickets_text(order)

    _assert_safe_email(subject, html_body)

    payload = {
        "from": _format_sender(sender),
        "to": [customer_email],
        "subject": subject,
        "html": html_body,
        "text": text_body,
    }
    if attachments:
        # Resend accepts attachments inline when they have a content_id; email
        # clients then render them via `<img src="cid:...">` in the HTML.
        payload["attachments"] = attachments
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "Idempotency-Key": f"tickets/{order.get('id') or order.get('reservation_token')}",
    }

    async with httpx.AsyncClient(timeout=httpx.Timeout(15.0, connect=5.0)) as client:
        response = None
        for attempt in range(3):
            response = await client.post(RESEND_URL, headers=headers, json=payload)
            if response.status_code != 429:
                break
            delay = float(response.headers.get("retry-after", 2 ** attempt))
            await asyncio.sleep(min(delay, 10))

    if response is None:
        raise RuntimeError("Resend: no response")
    if response.status_code >= 400:
        raise RuntimeError(
            f"Resend ticket send failed: HTTP {response.status_code}: {response.text[:400]}"
        )
    try:
        return response.json().get("id")
    except Exception:
        return None
