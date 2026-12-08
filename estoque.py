# =============================================================================
# estoque.py - Sistema web de Controle de Estoque com Árvore Binária de Busca
# Para abrir, digite no terminal:   py -m streamlit run estoque.py
# Telas (menu lateral): Painel, Planilha, Árvore, Percursos e Código
# =============================================================================

import os                      # usado para achar a pasta do projeto (tela "Código")
import pandas as pd            # biblioteca de tabelas (a planilha e o gráfico usam ela)
import streamlit as st         # biblioteca que cria a página web usando só Python
import banco                   # nosso arquivo que conversa com o MySQL
from arvore import BinaryTree  # nossa árvore binária de busca

# Produtos de exemplo, usados só quando o banco está vazio (na primeira vez que o programa roda)
# Os códigos foram escolhidos nesta ordem para formar uma árvore equilibrada
EXEMPLOS = [
    (50, "Arroz", 20, 25.90),     # vira a raiz
    (30, "Feijão", 15, 8.50),     # menor que 50 -> esquerda
    (70, "Café", 10, 18.00),      # maior que 50 -> direita
    (20, "Açúcar", 30, 4.99),     # menor que 30 -> esquerda do 30
    (40, "Sal", 25, 2.50),        # maior que 30 -> direita do 30
    (60, "Óleo", 12, 7.80),       # menor que 70 -> esquerda do 70
    (80, "Macarrão", 18, 5.40),   # maior que 70 -> direita do 70
]

st.set_page_config(page_title="Estoque - Árvore Binária", page_icon="📦", layout="wide")  # título da aba e página larga


# Formata um número como dinheiro brasileiro: 1228.5 -> "R$ 1.228,50"
def moeda(valor):
    texto = f"{valor:,.2f}"                                                  # formato americano: 1,228.50
    return "R$ " + texto.replace(",", "X").replace(".", ",").replace("X", ".")  # troca vírgula e ponto: 1.228,50


# Guarda uma mensagem e recarrega a página, para tudo aparecer já atualizado
def avisar(tipo, texto):
    st.session_state["mensagem"] = (tipo, texto)  # guarda a mensagem na memória da página
    st.rerun()                                    # roda a página de novo


# ----------------------------- CARREGAR A ÁRVORE -----------------------------
# O Streamlit roda este arquivo INTEIRO de novo a cada clique.
# Por isso a árvore fica guardada em st.session_state: é a "memória" que sobrevive entre os cliques.
if "arvore" not in st.session_state:  # só entra aqui na PRIMEIRA vez que a página abre
    try:                              # tenta falar com o MySQL
        banco.criarTabela()           # garante que o banco e a tabela existem
        if not banco.carregarProdutos():      # se a tabela está vazia
            banco.inserirExemplos(EXEMPLOS)   # grava os produtos de exemplo no banco
        arvore = BinaryTree()                 # cria a árvore vazia
        for codigo, nome, quantidade, preco in banco.carregarProdutos():  # lê os produtos do banco (ordem de cadastro)
            arvore.insert(codigo, nome, quantidade, float(preco))        # insere cada um na árvore
        st.session_state["arvore"] = arvore   # guarda a árvore na memória da página
        st.session_state["versao"] = 0        # número da versão da planilha (muda quando salvamos)
    except Exception as erro:  # se der erro (MySQL desligado, senha errada, config_db.py faltando...)
        st.error(f"Erro ao acessar o MySQL: {erro}")                       # mostra o erro na tela
        st.info("Confira o arquivo config_db.py (host, porta, usuário e senha).")  # dica de solução
        st.stop()  # para a página aqui

arvore = st.session_state["arvore"]  # pega a árvore guardada para usar no resto da página

# Se a última ação deixou uma mensagem, mostra como aviso flutuante no canto (e apaga com pop)
if "mensagem" in st.session_state:                       # existe mensagem guardada?
    tipo, texto = st.session_state.pop("mensagem")       # tira da memória: tipo ("ok"/"erro") e texto
    st.toast(texto, icon="✅" if tipo == "ok" else "❌")  # ✅ para sucesso, ❌ para erro

# Dados usados em várias telas
produtos = arvore.emOrdem(arvore.root, [])  # todos os produtos em ordem de código (EM-ORDEM)
valorTotal = arvore.valorTotal(arvore.root)  # valor do estoque inteiro (PÓS-ORDEM)

# ----------------------------- MENU LATERAL ----------------------------------
st.sidebar.title("📦 Estoque BST")  # nome do sistema no topo do menu
tela = st.sidebar.radio(            # lista de telas: o usuário escolhe uma
    "Menu",
    ["📊 Painel", "📋 Planilha", "🌳 Árvore", "🔁 Percursos", "💻 Código"],
)
st.sidebar.caption("Os dados ficam na árvore (memória) e no MySQL (disco).")  # legenda no rodapé do menu


# =============================================================================
# TELA 1 - PAINEL: resumo do estoque e gráfico
# =============================================================================
if tela == "📊 Painel":
    st.title("📊 Painel do estoque")  # título da tela
    c1, c2, c3 = st.columns(3)        # 3 cartões lado a lado
    c1.metric("Produtos", len(produtos))                          # quantos produtos (nós da árvore)
    c2.metric("Unidades em estoque", sum(n.quantidade for n in produtos))  # soma das quantidades
    c3.metric("Valor do estoque (pós-ordem)", moeda(valorTotal))  # valor total calculado pela pós-ordem

    if produtos:  # só desenha o gráfico se existir produto
        st.subheader("Valor por produto")  # subtítulo do gráfico
        grafico = pd.DataFrame({                                       # tabela usada pelo gráfico
            "Produto": [n.nome for n in produtos],                     # nome de cada produto
            "Valor (R$)": [n.quantidade * n.preco for n in produtos],  # valor = quantidade x preço
        })
        st.bar_chart(grafico, x="Produto", y="Valor (R$)", horizontal=True)  # gráfico de barras deitadas
        maior = max(produtos, key=lambda n: n.quantidade * n.preco)   # produto que vale mais no estoque
        st.info(f"Produto de maior valor em estoque: **{maior.nome}** ({moeda(maior.quantidade * maior.preco)})")  # destaque


# =============================================================================
# TELA 2 - PLANILHA: digitar, alterar e apagar produtos direto na tabela
# =============================================================================
elif tela == "📋 Planilha":
    st.title("📋 Planilha de produtos")  # título da tela
    st.caption("Clique numa célula para alterar, use a última linha para incluir e o 🗑️ para apagar. Depois clique em Salvar.")  # instruções

    # Monta a tabela a partir da árvore (em-ordem = ordenada por código)
    tabela = pd.DataFrame(
        [{"Código": n.codigo, "Nome": n.nome, "Quantidade": n.quantidade, "Preço": n.preco,
          "Subtotal": n.quantidade * n.preco} for n in produtos],  # uma linha por produto; Subtotal = qtd x preço
        columns=["Código", "Nome", "Quantidade", "Preço", "Subtotal"],  # ordem das colunas (vale mesmo vazia)
    )

    editada = st.data_editor(          # mostra a planilha que o usuário pode editar
        tabela,                        # dados iniciais
        num_rows="dynamic",            # permite incluir e apagar linhas
        hide_index=True,               # esconde a numeração do pandas
        use_container_width=True,      # ocupa a largura toda
        disabled=["Subtotal"],         # Subtotal é calculado, não se digita
        key=f"planilha{st.session_state['versao']}",  # chave nova depois de salvar = planilha recarregada
        column_config={                                # formato de cada coluna
            "Código": st.column_config.NumberColumn(min_value=1, step=1, format="%d"),        # inteiro
            "Quantidade": st.column_config.NumberColumn(min_value=0, step=1, format="%d"),    # inteiro
            "Preço": st.column_config.NumberColumn(min_value=0.0, step=0.01, format="R$ %.2f"),     # dinheiro
            "Subtotal": st.column_config.NumberColumn(format="R$ %.2f"),                      # dinheiro
        },
    )

    # Linha de TOTAL embaixo da planilha
    t1, t2 = st.columns(2)                                            # 2 colunas
    t1.metric("Total de unidades", sum(n.quantidade for n in produtos))  # soma das quantidades
    t2.metric("Valor total (pós-ordem)", moeda(valorTotal))          # soma dos subtotais pela pós-ordem

    b1, b2 = st.columns(2)  # 2 botões lado a lado
    salvar = b1.button("💾 Salvar alterações", type="primary", use_container_width=True)  # botão salvar
    b2.download_button(                                              # botão para baixar a planilha
        "⬇️ Baixar planilha (CSV)",                                  # texto do botão
        tabela.to_csv(index=False, sep=";", decimal=",").encode("utf-8-sig"),  # CSV no formato do Excel brasileiro
        file_name="estoque.csv",                                     # nome do arquivo baixado
        use_container_width=True,                                    # ocupa a coluna toda
    )

    if salvar:  # quando clicar em "Salvar alterações"
        linhas = editada.dropna(how="all")  # ignora linhas totalmente vazias
        incompleta = linhas[["Código", "Nome", "Quantidade", "Preço"]].isna().any(axis=1).any()  # tem célula vazia?
        codigos = [int(c) for c in linhas["Código"].dropna()]  # lista dos códigos digitados
        if incompleta:                                    # alguma linha com célula vazia
            avisar("erro", "Preencha código, nome, quantidade e preço em todas as linhas.")
        elif len(codigos) != len(set(codigos)):           # o mesmo código aparece 2 vezes
            avisar("erro", "Existe código repetido na planilha. Na árvore cada código é único.")
        else:
            antigos = {n.codigo for n in produtos}         # códigos que existiam antes de editar
            novos = {int(l["Código"]): l for l in linhas.to_dict("records")}  # código -> linha digitada
            removidos = antigos - set(novos)               # sumiram da planilha = apagar
            incluidos, alterados = 0, 0                    # contadores para a mensagem final

            for codigo in removidos:                       # para cada código apagado
                arvore.remover(codigo)                     # remove da árvore (3 casos)
                banco.removerProduto(codigo)               # apaga do MySQL

            for codigo, linha in novos.items():            # para cada linha da planilha
                nome = str(linha["Nome"]).strip()          # nome sem espaços nas pontas
                quantidade = int(linha["Quantidade"])      # quantidade inteira
                preco = round(float(linha["Preço"]), 2)    # preço com 2 casas
                no = arvore.buscar(codigo)                 # procura o código na árvore
                if no is None:                             # não existia: é produto novo
                    arvore.insert(codigo, nome, quantidade, preco)          # insere na árvore
                    banco.inserirProduto(codigo, nome, quantidade, preco)   # grava no MySQL
                    incluidos += 1                                          # conta mais um incluído
                elif (no.nome, no.quantidade, no.preco) != (nome, quantidade, preco):  # existia e mudou
                    no.nome, no.quantidade, no.preco = nome, quantidade, preco          # altera o nó
                    banco.atualizarProduto(codigo, nome, quantidade, preco)            # altera no MySQL
                    alterados += 1                                                      # conta mais um alterado

            st.session_state["versao"] += 1  # troca a chave da planilha para ela recarregar com os dados novos
            avisar("ok", f"Salvo: {incluidos} incluído(s), {alterados} alterado(s), {len(removidos)} removido(s).")


# =============================================================================
# TELA 3 - ÁRVORE: desenho, busca com caminho destacado e remoção
# =============================================================================
elif tela == "🌳 Árvore":
    st.title("🌳 Árvore binária de busca")  # título da tela
    c1, c2, c3 = st.columns([2, 1, 1])      # campo largo + 2 botões
    codigo = c1.number_input("Código", min_value=1, step=1)  # código para buscar ou remover
    c2.write("")  # espaço para alinhar o botão com o campo
    c3.write("")  # espaço para alinhar o botão com o campo
    if c2.button("🔍 Buscar", use_container_width=True):  # quando clicar em "Buscar"
        st.session_state["busca"] = arvore.caminhoBusca(int(codigo))  # guarda (caminho, encontrou)
    if c3.button("🗑️ Remover", use_container_width=True):  # quando clicar em "Remover"
        st.session_state.pop("busca", None)                  # apaga o destaque da busca anterior
        if arvore.remover(int(codigo)):                      # tenta remover da árvore
            banco.removerProduto(int(codigo))                # removeu: apaga também do MySQL
            st.session_state["versao"] += 1                  # a planilha precisa recarregar
            avisar("ok", f"Produto {int(codigo)} removido.")  # mensagem de sucesso
        else:                                                # não existia
            avisar("erro", "Produto não encontrado.")        # mensagem de erro

    caminho, encontrou = st.session_state.get("busca", ([], False))  # resultado da última busca (ou vazio)
    if caminho:                                               # se houve uma busca
        passos = " → ".join(str(c) for c in caminho)          # monta o texto 50 → 30 → 40
        if encontrou:                                         # achou o produto
            no = arvore.buscar(caminho[-1])                   # pega o nó encontrado (o último do caminho)
            if no is not None:                                # (ele pode ter sido removido depois da busca)
                st.success(f"Encontrado em {len(caminho)} passo(s): {passos}  |  {no.nome}, {no.quantidade} un., {moeda(no.preco)}")
        else:                                                 # não achou
            st.error(f"Não encontrado. Caminho percorrido: {passos} → vazio")  # mostra até onde foi

    if arvore.isEmpty():                                      # árvore sem nós
        st.info("A árvore está vazia. Inclua produtos na Planilha.")  # aviso
    else:                                                     # árvore com nós
        st.graphviz_chart(arvore.desenho(caminho), use_container_width=True)  # desenho com o caminho em vermelho
    st.caption("Menor vai para a esquerda, maior vai para a direita. Em vermelho: caminho da última busca.")  # legenda


# =============================================================================
# TELA 4 - PERCURSOS: as três ordens de visita lado a lado
# =============================================================================
elif tela == "🔁 Percursos":
    st.title("🔁 Percursos da árvore")  # título da tela

    # Transforma uma lista de nós em linhas de tabela, numerando a ordem de visita
    def tabela(nos):
        return pd.DataFrame([{"Ordem": i + 1, "Código": n.codigo, "Nome": n.nome} for i, n in enumerate(nos)])

    col1, col2, col3 = st.columns(3)  # 3 colunas, uma para cada percurso
    with col1:                        # coluna da PRÉ-ORDEM
        st.subheader("Pré-ordem")     # título
        st.caption("Raiz → esquerda → direita. Reinserindo nessa ordem, a árvore fica igual.")  # para que serve
        st.dataframe(tabela(arvore.preOrdem(arvore.root, [])), hide_index=True, use_container_width=True)
    with col2:                        # coluna da EM-ORDEM
        st.subheader("Em-ordem")      # título
        st.caption("Esquerda → raiz → direita. Sai em ordem crescente de código (relatório).")  # para que serve
        st.dataframe(tabela(arvore.emOrdem(arvore.root, [])), hide_index=True, use_container_width=True)
    with col3:                        # coluna da PÓS-ORDEM
        st.subheader("Pós-ordem")     # título
        st.caption("Esquerda → direita → raiz. Filhos antes do pai: usada no valor total.")  # para que serve
        st.dataframe(tabela(arvore.posOrdem(arvore.root, [])), hide_index=True, use_container_width=True)
    st.metric("Valor total calculado pela pós-ordem", moeda(valorTotal))  # resultado da pós-ordem


# =============================================================================
# TELA 5 - CÓDIGO: mostra o código-fonte comentado dentro da página
# =============================================================================
elif tela == "💻 Código":
    st.title("💻 Código-fonte")  # título da tela
    arquivo = st.selectbox(      # escolhe qual arquivo mostrar
        "Arquivo",
        ["arvore.py", "banco.py", "estoque.py"],
        format_func=lambda a: {"arvore.py": "arvore.py: a árvore binária de busca",
                               "banco.py": "banco.py: conexão com o MySQL",
                               "estoque.py": "estoque.py: esta página web"}[a],  # descrição de cada arquivo
    )
    pasta = os.path.dirname(os.path.abspath(__file__))              # pasta onde está este programa
    with open(os.path.join(pasta, arquivo), encoding="utf-8") as f:  # abre o arquivo escolhido
        st.code(f.read(), language="python", line_numbers=True)     # mostra com cores e números de linha
