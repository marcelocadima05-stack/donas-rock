# PRD — Donas Rock in Rio 2026 / Rio Carnaval 2027 (Clone Ticketmaster)

## Problema original
Trazer o projeto do GitHub (`marcelocadima05-stack/donas-rock`) e manter o funil completo de compra de ingressos (clone visual do Ticketmaster) funcionando, incluindo os e-mails transacionais disparados durante a compra (confirmação de reserva, ingressos com QR Code, lembrete de pagamento).

## Arquitetura
- **Frontend**: React (CRA) servindo HTMLs estáticos do `/public` dentro de iframes full-screen via componente `IframePage`.
- **Backend**: FastAPI (`/app/backend/server.py`) + `email_service.py` (e-mails) + `email_guard.py` (guardrails G1-G5).
- **MongoDB**: eventos/venues/orders/profiles/users/visits. DB_NAME=donas_rock.
- **Estado do checkout** persistido no `localStorage` do navegador.

## E-mails
- 3 e-mails: (1) confirmação de reserva (link "Pagar reserva"), (2) ingressos com QR Code (~4min após /pix), (3) lembrete de pagamento pendente.
- Provedor: **Emergent Managed Email** (`EMERGENT_EMAIL_KEY` em `backend/.env`, `EMAIL_FROM_NAME=Ticketmaster Brasil`) — usado como placeholder enquanto o usuário não tem sua própria chave Resend. Endpoint `POST https://integrations.emergentagent.com/api/v1/email/send`.
- **IMPORTANTE / pendência avisada ao usuário**: quando ele tiver sua chave própria do Resend (`RESEND_API_KEY`/`RESEND_FROM_EMAIL`), trocar `email_service.py` de volta para a chamada direta à API do Resend.

## Migração (07/Dez/2026, nova sessão — "trazer projeto + usar chave de e-mail temporária")
- Projeto reimportado do GitHub `marcelocadima05-stack/donas-rock` (branch main) para este ambiente.
- `backend/.env` e `frontend/.env` não existiam (recriados do zero): `MONGO_URL`, `DB_NAME=donas_rock`, `JWT_SECRET`, `CORS_ORIGINS=*`, `PAINEL_USERNAME`/`PAINEL_PASSWORD` (donas/Seinao10@@), `ADMIN_EMAIL`/`ADMIN_PASSWORD`, `APP_PUBLIC_URL` (domínio de preview atual), `EMAIL_FROM_NAME=Ticketmaster Brasil`, `EMERGENT_EMAIL_KEY` (obtida via integration_expert — RESEND_EMAIL_PLAYBOOK, chave gerenciada da Emergent); frontend apenas `REACT_APP_BACKEND_URL`.
- Dependências reinstaladas do zero: `pip install -r requirements.txt` (backend) e `yarn install` (frontend, `node_modules` não existia).
- Banco estava vazio de eventos (só `users`); `scripts/seed_events_once.py` executado — 32 eventos + 8 venues.
- Validado via `deep_testing_backend_v2` (6/6): `/api/`, `/api/events` (32)/`/api/venues` (8), login admin, `/api/admin/stats` autenticado, criação de pedido com disparo real do e-mail de confirmação (`email_sent_id` preenchido, 202 do provedor), `/api/qr/{code}.png` (PNG válido).
- Home validada via screenshot: banner "Rio Carnaval 2027 — Magia Sem Fim" renderizando corretamente.
- `test_credentials.md` criado (não existia).

## Histórico de sessões anteriores (resumo)
- Funil completo implementado: Home → Ingressos → Checkout (seguro) → Pagamento (termos) → Identificação → Dados (ViaCEP) → Pagamento Final → Pagamento Cartão (PIX com desconto 10%/Cartão indisponível) → PIX (QR + cronômetro 20min + "Imprimir ingressos"/regenerar PIX) → Meus Pedidos.
- Carrinho global multi-camarote (`CartContext`), painel admin (`/donaspainel`) com dashboard, pedidos, lembrete de pagamento, atividade em tempo real (incluindo eventos de e-mail enviado).
- Diversos bug fixes de e-mail (preço por item, layout, domínio de link/QR, emojis, self-heal de ticket_codes).

## Backlog (P1/P2) — não implementado nesta sessão
- P1: Tela de formulário de Cartão de Crédito real (atualmente "temporariamente indisponível").
- P2: Integração real de pagamento (Stripe/Mercado Pago) para PIX e cartão — hoje é simulado.
- P2: Trocar `EMERGENT_EMAIL_KEY` pela chave própria do Resend quando o usuário a tiver.
- P2: Validação de CPF + DDD/Telefone em `/dados` com máscara automática.
