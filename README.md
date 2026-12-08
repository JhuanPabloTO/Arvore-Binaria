# Árvore Binária de Busca: Controle de Estoque

Sistema web em Python que controla o estoque de produtos usando uma **Árvore Binária de Busca (BST)**.
O código do produto é a chave da árvore, e os dados ficam salvos no **MySQL**.

## Arquivos

| Arquivo | Para que serve |
|---|---|
| `arvore.py` | A árvore: inserir, buscar, remover (3 casos), pré/em/pós-ordem, valor total e desenho |
| `banco.py` | Conversa com o MySQL: cria a tabela, carrega, insere, altera e remove produtos |
| `estoque.py` | O sistema web (Streamlit), com menu lateral e as telas Painel, Planilha, Árvore, Percursos e Código |
| `config_db_exemplo.py` | Modelo da configuração do banco (copie para `config_db.py` e coloque a senha) |
| `iniciar.bat` | Abre o sistema com dois cliques |
| `roteiro.md` | Roteiro da apresentação |

## Como rodar

1. Instale as bibliotecas:
   ```
   py -m pip install -r requirements.txt
   ```
2. Copie `config_db_exemplo.py` para `config_db.py` e coloque a senha do seu MySQL.
3. Abra o sistema:
   ```
   py -m streamlit run estoque.py
   ```
   ou dê dois cliques em `iniciar.bat`. O navegador abre sozinho.

Na primeira vez, o programa cria o banco `estoque_bst`, a tabela `produtos` e 7 produtos de exemplo.
