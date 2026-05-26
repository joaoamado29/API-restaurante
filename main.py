import os
import random
from typing import Dict, Any
import pymysql
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field

# Carrega as variáveis definidas no arquivo .env
load_dotenv()

# Inicialização da instância do FastAPI
app = FastAPI(
    title="Sabor Rápido - API de Pagamentos",
    description="Serviço REST desenvolvido sob metodologia RAD para processamento de transações.",
    version="1.0.0"
)

# Configurações para acessar o SGBD mysql
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "127.0.0.1"),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "sabor_rapido_db"),
    "port": int(os.getenv("DB_PORT", "3306")),
}

def obter_conexao():
    """Estabelece e retorna uma conexão ativa com banco de dados MySQL."""
    try:
        conexao = pymysql.connect(**DB_CONFIG)
        return conexao
    except pymysql.MySQLError as error:
        print(f"Erro de coneção com SGBD: {error}")

# -------------------------------------------------------------
# Modelo de Dados Pydantic (Camada de Validação de Entrada)
# -------------------------------------------------------------
class SolicitacaoPagamento(BaseModel):
    # Definir regras estridas para os dados de entrada sando a classe Field
    id_pedido: int = Field(..., description="Identificador numerico do pedido", gt=0)
    valor_total: float = Field(..., description="Valor total da transação financeira", gt=0)
    metodo_pagamento: str = Field(..., description="Forma de pagamento utilizada (Ex: Cartão, Pix, Dinheiro)")

# -------------------------------------------------------------
# Endpoint POST: Processament de Pagamentos
# -------------------------------------------------------------
@app.post("/pagamentos", status_code=status.HTTP_201_CREATED, summary="Registrar e processar um pagamento") # mapear rotas da api
def processar_pagamento(pagamento: SolicitacaoPagamento) -> Dict[str, Any]:
    # A validação sintática do JSON de entrada ocorre de forma automatizada pelo FastAPI
    id_pedido = pagamento.id_pedido

    if pagamento.metodo_pagamento.lower() == "pix":
        valor_total = pagamento.valor_total * 0.9
    else:
        valor_total = pagamento.valor_total
        
    if pagamento.metodo_pagamento.lower() in ["pix", "cartão", "dinheiro"]:
        detail="OKKKK"
        metodo_pagamento = pagamento.metodo_pagamento
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Metodo de pagamento inválido.")

    # Simulação da inteligência de negócios do adquirente financeiro
    # Pagamentos em dinheiro são sempre aprovados automaticamente
    # Outros métodos possuem 10% de probabilidade estatística de recusa para testes do fluxo
    status_simulado = (
        "Aprovado"
        if metodo_pagamento.lower() == "dinheiro"
        else random.choices(["Aprovado", "Recusado"], weights=[90, 10])[0]
    )

    conexao = obter_conexao()
    if not conexao:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Não foi possível estabelecer conexão com banco de dados de pagamentos."

        )
    try:
        cursor = conexao.cursor()

        # Parametrização segura (previnir SQL Injection)
        sql_insert = """
            INSERT INTO PAGAMENTO (id_pedido, valor_total, metodo_pagamento, status_pagamento)
            VALUES(%s, %s, %s, %s);
        """

        cursor.execute(
            sql_insert, (id_pedido, valor_total, metodo_pagamento, status_simulado)
        )

        # Confirmar transação (obrigatória para operações de alteração DML)
        conexao.commit()

        cursor.close()
        conexao.close()

        return {
            "mensagem": "Pagamento processado com sucesso!",
            "id_pedido": id_pedido,
            "status": status_simulado,
            "valor_total": valor_total
        }
    
    except pymysql.IntegrityError:
        #Tratamento de erro disparado pela restrição de chave única (id_pedido UNIQUE)
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Já existe um registro de pagamento para o pedido ID {id_pedido}"
        )
    
    except pymysql.MySQLError as err:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro interno de processamento de banco de dados: {err}"
        )
    
# --------------------------------------------------
# Endpoint GET: Consulta de Status de Pagamento
# --------------------------------------------------
@app.get("/pagamentos/{id_pedido}", summary="Consultar dados de um pagamento existente")
def consultar_pagamento(id_pedido: int) -> Dict[str, Any]:
    conexao = obter_conexao()
    if not conexao:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Não foi possível estabelecer conexão com o banco de dados."
)
    
    try:
        # Configura o cursor para retornar os registros formatados como dict
        cursor = conexao.cursor(pymysql.cursors.DictCursor)

        sql_select = "SELECT * FROM PAGAMENTO WHERE id_pedido = %s"
        cursor.execute(sql_select, (id_pedido,))
        registro = cursor.fetchone()

        cursor.close()
        conexao.close()

        if not registro:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"O pagamento associado ao pedido {id_pedido} não foi encontrado."
            )
        
        return registro
    
    except pymysql.MySQLError as err:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro de comunicação interno com a base de dados: {err}"
        )