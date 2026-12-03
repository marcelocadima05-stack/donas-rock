#====================================================================================================
# START - Testing Protocol - DO NOT EDIT OR REMOVE THIS SECTION
#====================================================================================================

# THIS SECTION CONTAINS CRITICAL TESTING INSTRUCTIONS FOR BOTH AGENTS
# BOTH MAIN_AGENT AND TESTING_AGENT MUST PRESERVE THIS ENTIRE BLOCK

# Communication Protocol:
# If the `testing_agent` is available, main agent should delegate all testing tasks to it.
#
# You have access to a file called `test_result.md`. This file contains the complete testing state
# and history, and is the primary means of communication between main and the testing agent.
#
# Main and testing agents must follow this exact format to maintain testing data. 
# The testing data must be entered in yaml format Below is the data structure:
# 
## user_problem_statement: {problem_statement}
## backend:
##   - task: "Task name"
##     implemented: true
##     working: true  # or false or "NA"
##     file: "file_path.py"
##     stuck_count: 0
##     priority: "high"  # or "medium" or "low"
##     needs_retesting: false
##     status_history:
##         -working: true  # or false or "NA"
##         -agent: "main"  # or "testing" or "user"
##         -comment: "Detailed comment about status"
##
## frontend:
##   - task: "Task name"
##     implemented: true
##     working: true  # or false or "NA"
##     file: "file_path.js"
##     stuck_count: 0
##     priority: "high"  # or "medium" or "low"
##     needs_retesting: false
##     status_history:
##         -working: true  # or false or "NA"
##         -agent: "main"  # or "testing" or "user"
##         -comment: "Detailed comment about status"
##
## metadata:
##   created_by: "main_agent"
##   version: "1.0"
##   test_sequence: 0
##   run_ui: false
##
## test_plan:
##   current_focus:
##     - "Task name 1"
##     - "Task name 2"
##   stuck_tasks:
##     - "Task name with persistent issues"
##   test_all: false
##   test_priority: "high_first"  # or "sequential" or "stuck_first"
##
## agent_communication:
##     -agent: "main"  # or "testing" or "user"
##     -message: "Communication message between agents"

# Protocol Guidelines for Main agent
#
# 1. Update Test Result File Before Testing:
#    - Main agent must always update the `test_result.md` file before calling the testing agent
#    - Add implementation details to the status_history
#    - Set `needs_retesting` to true for tasks that need testing
#    - Update the `test_plan` section to guide testing priorities
#    - Add a message to `agent_communication` explaining what you've done
#
# 2. Incorporate User Feedback:
#    - When a user provides feedback that something is or isn't working, add this information to the relevant task's status_history
#    - Update the working status based on user feedback
#    - If a user reports an issue with a task that was marked as working, increment the stuck_count
#    - Whenever user reports issue in the app, if we have testing agent and task_result.md file so find the appropriate task for that and append in status_history of that task to contain the user concern and problem as well 
#
# 3. Track Stuck Tasks:
#    - Monitor which tasks have high stuck_count values or where you are fixing same issue again and again, analyze that when you read task_result.md
#    - For persistent issues, use websearch tool to find solutions
#    - Pay special attention to tasks in the stuck_tasks list
#    - When you fix an issue with a stuck task, don't reset the stuck_count until the testing agent confirms it's working
#
# 4. Provide Context to Testing Agent:
#    - When calling the testing agent, provide clear instructions about:
#      - Which tasks need testing (reference the test_plan)
#      - Any authentication details or configuration needed
#      - Specific test scenarios to focus on
#      - Any known issues or edge cases to verify
#
# 5. Call the testing agent with specific instructions referring to test_result.md
#
# IMPORTANT: Main agent must ALWAYS update test_result.md BEFORE calling the testing agent, as it relies on this file to understand what to test next.

#====================================================================================================
# END - Testing Protocol - DO NOT EDIT OR REMOVE THIS SECTION
#====================================================================================================



#====================================================================================================
# Testing Data - Main Agent and testing sub agent both should log testing data below this section

## user_problem_statement
Enviar e-mail de confirmação de reserva via Resend APÓS o usuário clicar em
"Confirme a reserva" na tela /pagamento-final (NÃO ao clicar "Continuar" em
/dados). O e-mail deve conter os detalhes da reserva, totais e um botão
"Pagar reserva" que leva a /pagamento-cartao?token=TOKEN (com a reserva
pré-carregada). Sem link de fallback em texto abaixo do botão (ia para spam).

## backend:
  - task: "POST /api/orders — gera reservation_token e dispara e-mail Resend somente quando chamado"
    implemented: true
    working: "NA"
    file: "/app/backend/server.py (create_order), /app/backend/email_service.py"
    stuck_count: 0
    priority: "high"
    needs_retesting: true
    status_history:
      - working: "NA"
        agent: "main"
        comment: "Order Model agora inclui customer_email, reservation_token, email_sent_id, email_sent_at, email_error. Ao criar o pedido com customer_email, dispara _dispatch_reservation_email() via asyncio.create_task. RESEND_API_KEY/RESEND_FROM_EMAIL vindos dos secrets. APP_PUBLIC_URL em /app/backend/.env aponta para o preview atual. Removida a seção de link em texto abaixo do botão no e-mail."
  - task: "GET /api/reservations/{token} — retorna a reserva pelo token do link do e-mail"
    implemented: true
    working: "NA"
    file: "/app/backend/server.py"
    stuck_count: 0
    priority: "high"
    needs_retesting: true
    status_history:
      - working: "NA"
        agent: "main"
        comment: "Novo endpoint público (sem auth) que retorna a Order pelo reservation_token. 404 quando não existe. Aplica _apply_expiry."

## frontend:
  - task: "Campo E-mail em /dados + remoção do disparo precoce do e-mail"
    implemented: true
    working: "NA"
    file: "/app/frontend/public/dados.html"
    stuck_count: 1
    priority: "high"
    needs_retesting: true
    status_history:
      - working: "NA"
        agent: "main"
        comment: "Adicionado input #email (type=email), validação regex no updateContinue, prefill de dr_personal/dr_user e persistência em dr_personal.email no clique de Continuar."
      - working: false
        agent: "user"
        comment: "O e-mail chegou cedo demais: foi enviado ao clicar 'Continuar' em /dados, não ao clicar 'Confirme a reserva' em /pagamento-final."
      - working: "NA"
        agent: "main"
        comment: "FIX: removida a chamada window.drCreateOrder() em /dados.html. O pedido/e-mail agora só é criado em /pagamento-final (botão 'Confirme a reserva'), onde drCreateOrder já era invocado."
  - task: "/pagamento-cartao hydrate from ?token= (reserva do link do e-mail)"
    implemented: true
    working: "NA"
    file: "/app/frontend/public/pagamento-cartao.html"
    stuck_count: 0
    priority: "medium"
    needs_retesting: true
    status_history:
      - working: "NA"
        agent: "main"
        comment: "Adicionado hydrateFromToken() que faz GET /api/reservations/{token}, reconstrói dr_cart/dr_insurance/dr_personal/dr_order_backend_id/dr_reservation_token em localStorage e limpa a querystring."

## metadata:
  created_by: "main_agent"
  version: "1.1"
  test_sequence: 1
  run_ui: false

## test_plan:
  current_focus:
    - "POST /api/orders — gera reservation_token e dispara e-mail Resend somente quando chamado"
    - "GET /api/reservations/{token} — retorna a reserva pelo token do link do e-mail"
  stuck_tasks: []
  test_all: false
  test_priority: "high_first"

## agent_communication:
  - agent: "main"
    message: "Pedido do usuário: validar que o e-mail SÓ é enviado quando POST /api/orders é chamado com customer_email no payload, e verificar que GET /api/reservations/{token} retorna 200 com o Order correto e 404 para token inválido. NÃO testar frontend (usuário vai validar). Focar no backend. Credenciais em /app/memory/test_credentials.md. Env RESEND_API_KEY / RESEND_FROM_EMAIL já configurados via secrets (não ler/imprimir). Usar delivered@resend.dev como destinatário de teste."

#====================================================================================================
#----------------------------------------------------------------------------------------------------
# Testing agent (backend) - camarote orders capture validation
#----------------------------------------------------------------------------------------------------
# BLOCKED: no tests could run. /app/backend/.env and /app/frontend/.env do NOT exist, and /app/memory/test_credentials.md is missing.
# backend crashes at startup: server.py line 19 `os.environ['MONGO_URL']` -> KeyError (see /var/log/supervisor/backend.err.log).
# Public URL (APP_URL from supervisor) returns 502 on /api/orders; localhost:8001 not listening.
# Admin login route (from code): POST /api/admin/login {username,password} -> {token}; admin list: GET /api/admin/orders (Bearer). GET /api/orders is per-guest/user (X-Guest-Id), NOT admin-wide.
# Code review: POST /api/orders (server.py ~1496) persists event_slug/title/subtitle/venue/poster/session_label/sector_name/qty/half/with_insurance/subtotal/service_fee/insurance_amount/total/customer_name; NOTE customer_email is not persisted (payload field ignored, only billing is stored) - verify in OrderCreatePayload.


#----------------------------------------------------------------------------------------------------
# Testing agent (backend) - Resend reservation email flow (test_sequence 1)
#----------------------------------------------------------------------------------------------------
backend_results:
  - task: "POST /api/orders — gera reservation_token e dispara e-mail Resend somente quando chamado"
    working: true
    needs_retesting: false
    comment: "22/22 checks passed via /app/backend_test.py. With customer_email: 200, order_number 8 digits, reservation_token 32-hex, customer_email/billing echoed, status=pending. After ~4s admin GET shows email_sent_id set, email_sent_at ISO recent, email_error=null (Resend accepted). Without customer_email/billing.email: 200, token present, email_sent_id/at/error all null (no email fired). No Resend 401/403."
  - task: "GET /api/reservations/{token} — retorna a reserva pelo token do link do e-mail"
    working: true
    needs_retesting: false
    comment: "Valid token 200 with right id/customer_email; invalid token 404 detail 'Reserva não encontrada'; 'xx' 404. GET /api/ sanity OK."
  notes: "Minor: POST /api/admin/login expects {username,password} (donas / Seinao10@@), NOT admin@ticketmaster.com.br/admin123 (returns 422); test_credentials.md is inaccurate for that. Test orders were deleted by id after the run."
