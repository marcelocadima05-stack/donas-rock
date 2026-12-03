"""
Email service for Donas Rock in Rio / Ticketmaster clone.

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
        <p style="margin:16px 0 0;font-size:12px;color:#8a96ad;">Se o bot&atilde;o n&atilde;o abrir, copie e cole este link no navegador:<br>
          <span style="color:#026CDF;">{plain_url}</span>
        </p>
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
        "from": sender,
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
