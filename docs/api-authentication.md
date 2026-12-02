# Authentication API - B3 Analysis

## Overview

The system uses **Magic Link Authentication** - a passwordless authentication method where the user receives an access link by email.

### Authentication Flow

```
REGISTRATION (new users):
1. User fills in email + name + phone + date of birth
2. POST /api/auth/register → Account created + email with link sent
3. User clicks the link → GET /auth/verify?token=xxx (frontend)
4. Frontend verifies the token → POST /api/auth/verify-token
5. System returns JWT → Stored in localStorage

LOGIN (existing users):
1. User enters email → POST /api/auth/request-login
2. System sends email with link → Email contains a unique token
3. User clicks the link → GET /auth/verify?token=xxx (frontend)
4. Frontend verifies the token → POST /api/auth/verify-token
5. System returns JWT → Stored in localStorage

AUTHENTICATED REQUESTS:
Header: Authorization: Bearer <JWT>
```

## User Fields

| Field     | Type   | Required at Registration | Description                      |
| --------- | ------ | ------------------------ | -------------------------------- |
| email     | string | ✅ Yes                   | Unique user email                |
| name      | string | ✅ Yes                   | Full name                        |
| phone     | string | ✅ Yes                   | Phone number                     |
| birthDate | string | ✅ Yes                   | Date of birth (YYYY-MM-DD)       |

## Endpoints

### 1. Register a New User

```http
POST /api/auth/register
Content-Type: application/json

{
  "email": "usuario@exemplo.com",
  "name": "João Silva",
  "phone": "11999998888",
  "birthDate": "1990-05-15"
}
```

**Responses:**

```json
// 201 Created - Usuário criado
{
  "success": true,
  "message": "Conta criada! Verifique seu email para fazer login.",
  "data": {
    "id": "uuid-do-usuario",
    "email": "usuario@exemplo.com",
    "name": "João Silva"
  }
}

// 400 Bad Request - Campo obrigatório vazio
{
  "success": false,
  "error": "Nome é obrigatório",
  "code": "VALIDATION_ERROR"
}

// 400 Bad Request - Email já cadastrado
{
  "success": false,
  "error": "Este email já está cadastrado. Use o login.",
  "code": "VALIDATION_ERROR"
}
```

---

### 2. Request Login (Existing Users)

```http
POST /api/auth/request-login
Content-Type: application/json

{
  "email": "usuario@exemplo.com"
}
```

**Responses:**

```json
// 200 OK - Email enviado
{
  "success": true,
  "message": "Link de acesso enviado! Verifique seu email."
}

// 400 Bad Request - Email inválido
{
  "success": false,
  "error": "Email inválido",
  "code": "INVALID_EMAIL"
}

// 404 Not Found - Email não cadastrado
{
  "success": false,
  "error": "Email não cadastrado. Faça seu registro primeiro.",
  "code": "USER_NOT_FOUND"
}

// 403 Forbidden - Conta desativada
{
  "success": false,
  "error": "Conta desativada. Entre em contato com o suporte.",
  "code": "USER_INACTIVE"
}
```

**Behavior:**

- Only emails that are already registered can request a login
- New users must use `/api/auth/register`
- The user's previous tokens are invalidated
- Token expires in 15 minutes
- In development, the link is printed to the backend console

---

### 3. Verify Token

```http
POST /api/auth/verify-token
Content-Type: application/json

{
  "token": "abc123..."
}
```

**Responses:**

```json
// 200 OK - Token válido
{
  "success": true,
  "data": {
    "token": "eyJhbGciOiJIUzI1NiIs...",
    "user": {
      "id": "uuid-do-usuario",
      "email": "usuario@exemplo.com",
      "name": "João Silva"
    }
  }
}

// 400 Bad Request - Token não encontrado
{
  "success": false,
  "error": "Link inválido",
  "code": "TOKEN_NOT_FOUND"
}

// 400 Bad Request - Token expirado
{
  "success": false,
  "error": "Link expirado. Solicite um novo.",
  "code": "TOKEN_EXPIRED"
}

// 400 Bad Request - Token já utilizado
{
  "success": false,
  "error": "Este link já foi utilizado",
  "code": "TOKEN_ALREADY_USED"
}
```

---

### 4. Get Authenticated User Data

```http
GET /api/auth/me
Authorization: Bearer <JWT>
```

**Responses:**

```json
// 200 OK
{
  "success": true,
  "data": {
    "id": "uuid-do-usuario",
    "email": "usuario@exemplo.com",
    "name": "João Silva",
    "phone": "11999998888",
    "birthDate": "1990-05-15",
    "createdAt": "2026-01-30T10:00:00.000Z",
    "lastLoginAt": "2026-01-30T14:30:00.000Z"
  }
}

// 401 Unauthorized - Token não fornecido
{
  "error": "Token de autenticação não fornecido",
  "code": "UNAUTHORIZED"
}

// 403 Forbidden - Token expirado
{
  "error": "Token expirado. Faça login novamente.",
  "code": "TOKEN_EXPIRED"
}
```

---

### 5. Update Profile

```http
PUT /api/auth/update-profile
Authorization: Bearer <JWT>
Content-Type: application/json

{
  "name": "João Silva Atualizado",
  "phone": "11888887777",
  "birthDate": "1990-05-20"
}
```

**Responses:**

```json
// 200 OK
{
  "success": true,
  "data": {
    "id": "uuid-do-usuario",
    "email": "usuario@exemplo.com",
    "name": "João Silva Atualizado",
    "phone": "11888887777",
    "birthDate": "1990-05-20"
  }
}
```

---

### 6. Logout

```http
POST /api/auth/logout
Authorization: Bearer <JWT>
```

**Responses:**

```json
// 200 OK
{
  "success": true,
  "message": "Logout realizado com sucesso"
}
```

**Note:** Since the JWT is stateless, the actual logout is performed on the frontend by removing the token from localStorage.

---

## Configuration

### Environment Variables

```env
# JWT
JWT_SECRET=sua-chave-secreta-muito-segura
JWT_EXPIRATION_HOURS=168  # 7 dias

# Email Provider
EMAIL_PROVIDER=console  # console (dev) ou resend (produção)
RESEND_API_KEY=re_xxx   # Necessário se EMAIL_PROVIDER=resend

# Frontend
FRONTEND_URL=http://localhost:8888
```

### Email in Development

With `EMAIL_PROVIDER=console`, the magic link is printed to the console:

```
📧 [CONSOLE EMAIL SERVICE - DEV MODE]
   To: usuario@exemplo.com
   Magic Link: http://localhost:8888/auth/verify?token=abc123...
```

To test via curl, get the token directly from the database:

```bash
sqlite3 backend/database/auth.db "SELECT token FROM magic_link_tokens WHERE used_at IS NULL ORDER BY created_at DESC LIMIT 1;"
```

---

## Security

- **Magic Link tokens** expire in 15 minutes
- **Tokens are single-use** - once verified, they cannot be reused
- **JWT tokens** expire in 7 days (configurable)
- **Passwords are not stored** - authentication is by email only

## Testing

### Full test flow:

```bash
# 1. Registrar novo usuário
curl -X POST http://localhost:9000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "teste@exemplo.com", "name": "Teste", "phone": "11999990000", "birthDate": "1990-01-01"}'

# 2. Obter token do banco (dev)
TOKEN=$(sqlite3 backend/database/auth.db "SELECT token FROM magic_link_tokens WHERE used_at IS NULL ORDER BY created_at DESC LIMIT 1;")

# 3. Verificar token
JWT=$(curl -s -X POST http://localhost:9000/api/auth/verify-token \
  -H "Content-Type: application/json" \
  -d "{\"token\": \"$TOKEN\"}" | jq -r '.data.token')

# 4. Usar JWT para acessar endpoints protegidos
curl http://localhost:9000/api/auth/me \
  -H "Authorization: Bearer $JWT"

# 5. Tentar login (usuário já existe)
curl -X POST http://localhost:9000/api/auth/request-login \
  -H "Content-Type: application/json" \
  -d '{"email": "teste@exemplo.com"}'

# 6. Login com email não cadastrado (deve falhar)
curl -X POST http://localhost:9000/api/auth/request-login \
  -H "Content-Type: application/json" \
  -d '{"email": "naoexiste@exemplo.com"}'
# Retorna: {"code":"USER_NOT_FOUND","error":"Email não cadastrado...","success":false}
```

---

## Protected Routes

All system routes require JWT authentication (except the public auth routes):

### Public Routes (no authentication)

| Endpoint                       | Method | Description                 |
| ------------------------------ | ------ | --------------------------- |
| `GET /`                        | GET    | API information             |
| `POST /api/auth/register`      | POST   | Register a new user         |
| `POST /api/auth/request-login` | POST   | Request magic link          |
| `POST /api/auth/verify-token`  | POST   | Verify token and get JWT    |

### Protected Routes (JWT required)

**Stock Analysis:**
| Endpoint | Method | Description |
| ------------------------------ | ------ | -------------------------------- |
| `GET /api/stocks-basic` | GET | List basic stocks |
| `POST /api/analyze-selected` | POST | Full technical analysis |
| `GET /api/stock/<symbol>` | GET | Stock details |
| `GET /api/ai-analysis/<symbol>` | GET | AI analysis |
| `POST /api/ai-analysis-batch` | POST | Batch AI analysis |
| `GET /api/generate-prompt/<symbol>` | GET | Generate prompt for external AI |

**Authentication:**
| Endpoint | Method | Description |
| ----------------------------- | ------ | -------------------------------- |
| `GET /api/auth/me` | GET | Authenticated user data |
| `POST /api/auth/logout` | POST | Logout |
| `PUT /api/auth/update-profile` | PUT | Update profile |

**Simulator:**
| Endpoint | Method | Description |
| -------------------------------------------- | ------ | --------------------------- |
| `GET /api/simulator/portfolios` | GET | List portfolios |
| `POST /api/simulator/portfolios` | POST | Create portfolio |
| `GET /api/simulator/portfolios/<id>` | GET | Portfolio details |
| `PUT /api/simulator/portfolios/<id>` | PUT | Update portfolio |
| `DELETE /api/simulator/portfolios/<id>` | DELETE | Delete portfolio |
| `GET /api/simulator/portfolios/<id>/trades` | GET | List trades |
| `POST /api/simulator/portfolios/<id>/trades` | POST | Create trade |
| `GET /api/simulator/trades/<id>` | GET | Trade details |
| `DELETE /api/simulator/trades/<id>` | DELETE | Delete trade |
| `GET /api/simulator/portfolios/<id>/positions` | GET | Current positions |
| `GET /api/simulator/portfolios/<id>/summary` | GET | Portfolio summary |

### Authentication Header

For all protected routes, include the header:

```http
Authorization: Bearer <JWT>
```

### Example of Accessing Protected Routes

```bash
# Após obter o JWT via /api/auth/verify-token

# Listar ações (protegido)
curl http://localhost:9000/api/stocks-basic \
  -H "Authorization: Bearer $JWT"

# Análise técnica (protegido)
curl -X POST http://localhost:9000/api/analyze-selected \
  -H "Authorization: Bearer $JWT" \
  -H "Content-Type: application/json" \
  -d '{"symbols": ["PETR4", "VALE3"]}'

# Análise com IA (protegido)
curl http://localhost:9000/api/ai-analysis/PETR4 \
  -H "Authorization: Bearer $JWT"

# Sem autenticação retorna 401:
curl http://localhost:9000/api/stocks-basic
# Retorna: {"code":"UNAUTHORIZED","error":"Token de autenticação não fornecido"}
```
