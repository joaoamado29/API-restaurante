# Sabor Rápido — API de Pagamentos

Microsserviço REST de pagamentos da lanchonete fictícia **Sabor Rápido**, desenvolvido sob a
metodologia **RAD (Rapid Application Development)** com **FastAPI** e **MySQL**.

Recebe os dados de um pedido, processa a cobrança de forma simulada e registra o histórico de
transações de forma persistente.

## Stack

| Componente | Função |
|------------|--------|
| **Python** | Linguagem base |
| **FastAPI** | Framework web + documentação automática (Swagger) |
| **Pydantic** | Validação dos dados de entrada |
| **Uvicorn** | Servidor ASGI |
| **MySQL + PyMySQL** | SGBD e driver de conexão (DB-API 2.0) |
| **python-dotenv** | Carrega credenciais a partir do `.env` |

## Requisitos

- Python 3.10+
- Instância local do MySQL ativa

## Instalação

```powershell
# 1. (opcional) crie e ative um ambiente virtual
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. instale as dependências
pip install -r requirements.txt

# 3. configure as credenciais
Copy-Item .env.example .env   # depois edite o .env com seus dados
```

### Variáveis de ambiente (`.env`)

| Variável | Padrão | Descrição |
|----------|--------|-----------|
| `DB_HOST` | `127.0.0.1` | Host do MySQL |
| `DB_PORT` | `3306` | Porta do MySQL |
| `DB_USER` | `root` | Usuário |
| `DB_PASSWORD` | _(vazio)_ | Senha |
| `DB_NAME` | `sabor_rapido_db` | Nome do banco |

O `.env` **não deve ser versionado** (já está no `.gitignore`).

## Banco de dados

Execute o script abaixo no MySQL antes de subir a API:

```sql
CREATE DATABASE IF NOT EXISTS sabor_rapido_db;
USE sabor_rapido_db;

CREATE TABLE IF NOT EXISTS PAGAMENTO (
    id INT AUTO_INCREMENT PRIMARY KEY,
    id_pedido INT NOT NULL UNIQUE,
    valor_total DECIMAL(10, 2) NOT NULL,
    metodo_pagamento VARCHAR(30) NOT NULL,
    status_pagamento VARCHAR(20) NOT NULL,
    data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## Execução

```powershell
uvicorn main:app --reload
```

A API ficará disponível em `http://127.0.0.1:8000`.
Documentação interativa (Swagger UI): `http://127.0.0.1:8000/docs`.

## Endpoints

### `POST /pagamentos`
Registra e processa um pagamento.

Corpo da requisição:
```json
{
  "id_pedido": 1,
  "valor_total": 49.90,
  "metodo_pagamento": "Pix"
}
```

Regras de negócio:
- **Desconto Pix:** pagamentos via `Pix` recebem **10% de desconto** sobre o `valor_total`.
- **Validação de método:** apenas `Pix`, `Cartão` ou `Dinheiro` são aceitos; demais valores
  retornam `400 Bad Request`.
- **Simulação:** pagamentos em `Dinheiro` são sempre `Aprovado`; os demais têm 10% de chance
  de `Recusado`.

Respostas:
- `201 Created` — pagamento processado
- `400 Bad Request` — método de pagamento inválido
- `409 Conflict` — já existe pagamento para o `id_pedido`
- `500 Internal Server Error` — falha de banco de dados

### `GET /pagamentos/{id_pedido}`
Consulta os dados de um pagamento existente.

Respostas:
- `200 OK` — registro encontrado
- `404 Not Found` — pagamento inexistente
- `500 Internal Server Error` — falha de banco de dados

## Teste rápido

1. Acesse `http://127.0.0.1:8000/docs`
2. Expanda `POST /pagamentos` → **Try it out** → envie o payload de exemplo acima
3. Confirme a persistência: `SELECT * FROM PAGAMENTO;`

## Estrutura do projeto

```
.
├── main.py            # Aplicação FastAPI (endpoints e regras de negócio)
├── requirements.txt   # Dependências
├── .env.example       # Modelo de variáveis de ambiente
├── .gitignore
└── README.md
```
