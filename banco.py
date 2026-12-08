# =============================================================================
# banco.py - Tudo que conversa com o MySQL fica aqui.
# A árvore (arvore.py) organiza e busca os produtos na memória;
# o MySQL guarda os produtos para eles não sumirem quando o programa fecha.
# =============================================================================

import mysql.connector  # biblioteca que permite o Python se conectar ao MySQL
import config_db        # arquivo com host, porta, usuário e senha (NÃO vai para o GitHub)


# Abre uma conexão com o servidor MySQL (sem escolher banco ainda)
def conectarServidor():
    return mysql.connector.connect(       # cria a conexão usando os dados do config_db.py
        host=config_db.HOST,              # endereço do servidor (localhost = este computador)
        port=config_db.PORTA,             # porta do servidor MySQL (3306)
        user=config_db.USUARIO,           # usuário do MySQL (ex: root)
        password=config_db.SENHA,         # senha desse usuário
    )


# Abre uma conexão já dentro do banco do estoque
def conectar():
    conexao = conectarServidor()               # conecta no servidor
    conexao.database = config_db.BANCO         # entra no banco "estoque_bst"
    return conexao                             # devolve a conexão pronta para uso


# Cria o banco e a tabela, caso ainda não existam (roda toda vez que o programa abre)
def criarTabela():
    conexao = conectarServidor()  # conecta no servidor
    cursor = conexao.cursor()     # o cursor é quem executa os comandos SQL
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS {config_db.BANCO}")  # cria o banco se não existir
    cursor.execute(f"USE {config_db.BANCO}")                            # passa a usar esse banco
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS produtos (
            id INT AUTO_INCREMENT PRIMARY KEY,
            codigo INT NOT NULL UNIQUE,
            nome VARCHAR(100) NOT NULL,
            quantidade INT NOT NULL,
            preco DECIMAL(10, 2) NOT NULL
        )
    """)  # cria a tabela: id guarda a ORDEM de cadastro; codigo é a chave da árvore (UNIQUE = não repete)
    conexao.commit()  # confirma as alterações no banco
    conexao.close()   # fecha a conexão


# Lê todos os produtos NA ORDEM EM QUE FORAM CADASTRADOS (ORDER BY id)
# Isso faz a árvore ser montada de novo com o mesmo formato.
# (Se fosse ORDER BY codigo, a árvore viraria uma "linha reta" para a direita.)
def carregarProdutos():
    conexao = conectar()  # conecta no banco do estoque
    cursor = conexao.cursor()  # cria o cursor
    cursor.execute("SELECT codigo, nome, quantidade, preco FROM produtos ORDER BY id")  # busca os produtos
    produtos = cursor.fetchall()  # pega todas as linhas do resultado (lista de tuplas)
    conexao.close()               # fecha a conexão
    return produtos               # devolve a lista de produtos


# Grava um produto novo na tabela
def inserirProduto(codigo, nome, quantidade, preco):
    conexao = conectar()  # conecta no banco do estoque
    cursor = conexao.cursor()  # cria o cursor
    cursor.execute(
        "INSERT INTO produtos (codigo, nome, quantidade, preco) VALUES (%s, %s, %s, %s)",  # %s = lugar do valor
        (codigo, nome, quantidade, preco),  # valores que entram no lugar de cada %s (evita SQL Injection)
    )
    conexao.commit()  # confirma a gravação
    conexao.close()   # fecha a conexão


# Grava os produtos de exemplo. INSERT IGNORE pula os que já existem,
# assim não dá erro se a página for aberta duas vezes ao mesmo tempo
def inserirExemplos(exemplos):
    conexao = conectar()  # conecta no banco do estoque
    cursor = conexao.cursor()  # cria o cursor
    cursor.executemany(
        "INSERT IGNORE INTO produtos (codigo, nome, quantidade, preco) VALUES (%s, %s, %s, %s)",  # ignora repetidos
        exemplos,  # lista com todos os produtos de exemplo (executemany = executa uma vez para cada um)
    )
    conexao.commit()  # confirma a gravação
    conexao.close()   # fecha a conexão


# Altera nome, quantidade e preço de um produto que já existe
def atualizarProduto(codigo, nome, quantidade, preco):
    conexao = conectar()  # conecta no banco do estoque
    cursor = conexao.cursor()  # cria o cursor
    cursor.execute(
        "UPDATE produtos SET nome = %s, quantidade = %s, preco = %s WHERE codigo = %s",  # altera pelo código
        (nome, quantidade, preco, codigo),  # valores novos e o código do produto que vai mudar
    )
    conexao.commit()  # confirma a alteração
    conexao.close()   # fecha a conexão


# Apaga um produto da tabela pelo código
def removerProduto(codigo):
    conexao = conectar()  # conecta no banco do estoque
    cursor = conexao.cursor()  # cria o cursor
    cursor.execute("DELETE FROM produtos WHERE codigo = %s", (codigo,))  # apaga a linha desse código
    conexao.commit()  # confirma a exclusão
    conexao.close()   # fecha a conexão
