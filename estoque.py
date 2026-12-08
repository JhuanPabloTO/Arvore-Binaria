# =============================================================================
# estoque.py - Página web do Controle de Estoque com Árvore Binária de Busca
# Para abrir, digite no terminal:   py -m streamlit run estoque.py
# =============================================================================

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

st.set_page_config(page_title="Estoque - Árvore Binária", layout="wide")  # título da aba e página larga
st.title("📦 Controle de Estoque com Árvore Binária de Busca")             # título no topo da página

# O Streamlit roda este arquivo INTEIRO de novo a cada clique.
# Por isso a árvore fica guardada em st.session_state: é a "memória" que sobrevive entre os cliques.
if "arvore" not in st.session_state:  # só entra aqui na PRIMEIRA vez que a página abre
    try:                              # tenta falar com o MySQL
        banco.criarTabela()           # garante que o banco e a tabela existem
        if not banco.carregarProdutos():                      # se a tabela está vazia
            for codigo, nome, quantidade, preco in EXEMPLOS:  # para cada produto de exemplo
                banco.inserirProduto(codigo, nome, quantidade, preco)  # grava no banco
        arvore = BinaryTree()                                 # cria a árvore vazia
        for codigo, nome, quantidade, preco in banco.carregarProdutos():  # lê os produtos do banco
            arvore.insert(codigo, nome, quantidade, float(preco))        # insere cada um na árvore
        st.session_state["arvore"] = arvore                   # guarda a árvore na memória da página
    except Exception as erro:  # se der erro (MySQL desligado, senha errada, config_db.py faltando...)
        st.error(f"Não foi possível conectar ao MySQL: {erro}")             # mostra o erro na tela
        st.info("Confira o arquivo config_db.py (host, porta, usuário e senha).")  # dica de solução
        st.stop()  # para a página aqui, sem tentar mostrar o resto

arvore = st.session_state["arvore"]  # pega a árvore guardada para usar no resto da página

# Se a última ação deixou uma mensagem guardada, mostra ela agora (e apaga com pop)
if "mensagem" in st.session_state:                       # existe mensagem guardada?
    tipo, texto = st.session_state.pop("mensagem")       # tira da memória: tipo ("ok"/"erro") e texto
    if tipo == "ok":                                     # mensagem de sucesso
        st.success(texto)                                # mostra em verde
    else:                                                # mensagem de erro
        st.error(texto)                                  # mostra em vermelho


# Guarda a mensagem e recarrega a página, para o desenho já aparecer com a alteração
def avisar(tipo, texto):
    st.session_state["mensagem"] = (tipo, texto)  # guarda a mensagem na memória da página
    st.rerun()                                    # roda a página de novo, já atualizada


# ----------------------------- RESUMO NO TOPO --------------------------------
produtos = arvore.emOrdem(arvore.root, [])  # todos os produtos em ordem de código (EM-ORDEM)
coluna1, coluna2 = st.columns(2)            # divide o topo em 2 colunas
coluna1.metric("Produtos cadastrados", len(produtos))  # quantidade de produtos (nós da árvore)
coluna2.metric("Valor total do estoque (pós-ordem)", f"R$ {arvore.valorTotal(arvore.root):,.2f}")  # soma pela pós-ordem

# ----------------------------- DESENHO DA ÁRVORE -----------------------------
st.subheader("🌳 Árvore")  # subtítulo
if arvore.isEmpty():       # se a árvore não tem nenhum nó
    st.info("A árvore está vazia. Cadastre um produto.")  # avisa que está vazia
else:                                                     # se tem nós
    st.graphviz_chart(arvore.desenho())                   # desenha a árvore na tela

# ----------------------------- ABAS DE OPERAÇÕES -----------------------------
abaCadastrar, abaBuscar, abaAlterar, abaRemover, abaPercursos = st.tabs(
    ["➕ Cadastrar", "🔍 Buscar", "✏️ Alterar", "🗑️ Remover", "🔁 Percursos"]  # nomes das abas
)

# ABA CADASTRAR: insere na árvore e grava no banco
with abaCadastrar:                              # tudo dentro deste bloco aparece na aba "Cadastrar"
    with st.form("cadastrar", clear_on_submit=True):  # formulário (limpa os campos depois de enviar)
        codigo = st.number_input("Código", min_value=1, step=1)                 # campo do código (inteiro)
        nome = st.text_input("Nome")                                            # campo do nome
        quantidade = st.number_input("Quantidade", min_value=0, step=1)         # campo da quantidade
        preco = st.number_input("Preço (R$)", min_value=0.0, step=0.5, format="%.2f")  # campo do preço
        if st.form_submit_button("Cadastrar"):  # quando clicar no botão "Cadastrar"
            if not nome.strip():                # se o nome está em branco
                avisar("erro", "Digite o nome do produto.")  # avisa e não cadastra
            elif arvore.insert(int(codigo), nome.strip(), int(quantidade), preco):  # tenta inserir na árvore
                banco.inserirProduto(int(codigo), nome.strip(), int(quantidade), preco)  # deu certo: grava no banco
                avisar("ok", f"Produto {int(codigo)} cadastrado.")    # mensagem de sucesso
            else:                                                     # insert devolveu False
                avisar("erro", f"O código {int(codigo)} já existe.")  # código repetido não entra

# ABA BUSCAR: procura na árvore (não precisa ir ao banco)
with abaBuscar:                                                   # conteúdo da aba "Buscar"
    codigoBusca = st.number_input("Código para buscar", min_value=1, step=1, key="busca")  # campo do código
    if st.button("Buscar"):                                       # quando clicar em "Buscar"
        no = arvore.buscar(int(codigoBusca))                      # procura o código na árvore
        if no is None:                                            # não encontrou
            st.error("Produto não encontrado.")                   # avisa
        else:                                                     # encontrou
            st.success(f"{no.codigo} - {no.nome} | Quantidade: {no.quantidade} | Preço: R$ {no.preco:.2f}")  # mostra os dados

# ABA ALTERAR: muda nome, quantidade e preço (o código não muda, porque ele é a chave da árvore)
with abaAlterar:                                                  # conteúdo da aba "Alterar"
    with st.form("alterar"):                                      # formulário de alteração
        codigoAlt = st.number_input("Código do produto", min_value=1, step=1)          # qual produto alterar
        nomeAlt = st.text_input("Novo nome")                                           # nome novo
        quantidadeAlt = st.number_input("Nova quantidade", min_value=0, step=1)        # quantidade nova
        precoAlt = st.number_input("Novo preço (R$)", min_value=0.0, step=0.5, format="%.2f")  # preço novo
        if st.form_submit_button("Alterar"):                      # quando clicar em "Alterar"
            no = arvore.buscar(int(codigoAlt))                    # acha o nó na árvore
            if no is None:                                        # não existe
                avisar("erro", "Produto não encontrado.")         # avisa
            elif not nomeAlt.strip():                             # nome em branco
                avisar("erro", "Digite o novo nome.")             # avisa
            else:                                                 # existe e o nome foi digitado
                no.nome = nomeAlt.strip()                         # altera o nome no nó da árvore
                no.quantidade = int(quantidadeAlt)                # altera a quantidade no nó
                no.preco = precoAlt                               # altera o preço no nó
                banco.atualizarProduto(no.codigo, no.nome, no.quantidade, no.preco)  # salva a alteração no banco
                avisar("ok", f"Produto {no.codigo} alterado.")    # mensagem de sucesso

# ABA REMOVER: tira da árvore (3 casos) e apaga do banco
with abaRemover:                                                  # conteúdo da aba "Remover"
    codigoRem = st.number_input("Código para remover", min_value=1, step=1, key="remover")  # campo do código
    if st.button("Remover"):                                      # quando clicar em "Remover"
        if arvore.remover(int(codigoRem)):                        # tenta remover da árvore
            banco.removerProduto(int(codigoRem))                  # removeu: apaga também do banco
            avisar("ok", f"Produto {int(codigoRem)} removido.")   # mensagem de sucesso
        else:                                                     # remover devolveu False
            avisar("erro", "Produto não encontrado.")             # avisa

# ABA PERCURSOS: mostra a ordem de visita de cada percurso
with abaPercursos:                                                # conteúdo da aba "Percursos"
    # Transforma uma lista de nós em linhas de tabela (uma linha por produto)
    def tabela(nos):
        return [{"Código": n.codigo, "Nome": n.nome, "Qtd": n.quantidade, "Preço": n.preco} for n in nos]

    colPre, colEm, colPos = st.columns(3)  # 3 colunas, uma para cada percurso
    with colPre:                           # coluna da PRÉ-ORDEM
        st.markdown("**Pré-ordem** (raiz, esq, dir)")  # título
        st.caption("Reinserindo nessa ordem, a árvore fica igual.")  # para que serve
        st.dataframe(tabela(arvore.preOrdem(arvore.root, [])), hide_index=True)  # tabela da pré-ordem
    with colEm:                            # coluna da EM-ORDEM
        st.markdown("**Em-ordem** (esq, raiz, dir)")   # título
        st.caption("Relatório em ordem crescente de código.")       # para que serve
        st.dataframe(tabela(arvore.emOrdem(arvore.root, [])), hide_index=True)   # tabela da em-ordem
    with colPos:                           # coluna da PÓS-ORDEM
        st.markdown("**Pós-ordem** (esq, dir, raiz)")  # título
        st.caption("Filhos antes do pai: usada no valor total.")    # para que serve
        st.dataframe(tabela(arvore.posOrdem(arvore.root, [])), hide_index=True)  # tabela da pós-ordem
