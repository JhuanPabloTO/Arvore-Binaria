# =============================================================================
# arvore.py - Árvore Binária de Busca (BST) usada para controlar o estoque
# Cada nó da árvore é um produto. A CHAVE da árvore é o código do produto:
#   código MENOR que o do nó  -> vai para a ESQUERDA
#   código MAIOR que o do nó  -> vai para a DIREITA
# =============================================================================


# Classe que representa UM nó da árvore (ou seja, um produto do estoque)
class Node:
    # Construtor: é executado quando criamos um nó novo, ex: Node(50, "Arroz", 10, 25.90)
    def __init__(self, codigo, nome, quantidade, preco):
        self.codigo = codigo          # chave da árvore: é ela que decide se vai para esquerda ou direita
        self.nome = nome              # nome do produto (ex: "Arroz")
        self.quantidade = quantidade  # quantas unidades existem no estoque
        self.preco = preco            # preço de UMA unidade
        self.left = None              # filho da esquerda (começa vazio = None)
        self.right = None             # filho da direita (começa vazio = None)


# Classe que representa a árvore inteira
class BinaryTree:
    # Construtor: a árvore começa vazia, sem raiz
    def __init__(self):
        self.root = None  # root = raiz, o primeiro nó da árvore

    # Retorna True se a árvore está vazia (não tem raiz) e False se tem pelo menos 1 nó
    def isEmpty(self):
        return self.root is None  # se a raiz é None, não existe nenhum nó

    # -------------------------------------------------------------------------
    # INSERIR
    # -------------------------------------------------------------------------

    # Insere um produto novo. Retorna True se inseriu e False se o código já existia
    def insert(self, codigo, nome, quantidade, preco):
        # Árvore de busca não aceita chave repetida: se já existe esse código, recusa
        if self.buscar(codigo) is not None:
            return False  # avisa quem chamou que NÃO inseriu

        newNode = Node(codigo, nome, quantidade, preco)  # cria o nó que vai entrar na árvore

        # Se a árvore está vazia, o nó novo vira a raiz
        if self.isEmpty():
            self.root = newNode  # a raiz agora é o nó novo
            return True          # inseriu com sucesso

        self.insertRecursive(self.root, newNode)  # senão, procura o lugar começando pela raiz
        return True                               # inseriu com sucesso

    # Desce pela árvore até achar uma posição vazia para o nó novo
    def insertRecursive(self, currentNode, newNode):
        # Código menor que o nó atual -> o lugar dele é no lado ESQUERDO
        if newNode.codigo < currentNode.codigo:
            if currentNode.left is None:          # o filho da esquerda está vazio?
                currentNode.left = newNode        # sim: insere aqui
            else:                                 # não: já tem alguém ali
                self.insertRecursive(currentNode.left, newNode)  # continua descendo pela esquerda
        # Código maior -> o lugar dele é no lado DIREITO
        else:
            if currentNode.right is None:         # o filho da direita está vazio?
                currentNode.right = newNode       # sim: insere aqui
            else:                                 # não: já tem alguém ali
                self.insertRecursive(currentNode.right, newNode)  # continua descendo pela direita

    # -------------------------------------------------------------------------
    # BUSCAR
    # -------------------------------------------------------------------------

    # Procura um produto pelo código. Retorna o nó se achar, ou None se não existir
    def buscar(self, codigo):
        no = self.root  # começa a procura pela raiz
        # Repete enquanto ainda existir nó para olhar
        while no is not None:
            if codigo == no.codigo:   # achou o código procurado
                return no             # devolve o nó encontrado
            elif codigo < no.codigo:  # código procurado é menor
                no = no.left          # só pode estar à esquerda: desce para a esquerda
            else:                     # código procurado é maior
                no = no.right         # só pode estar à direita: desce para a direita
        return None  # chegou em um lugar vazio: o código não existe na árvore

    # Faz a mesma busca, mas guarda o CAMINHO percorrido (usado para pintar o caminho no desenho)
    # Retorna (lista de códigos visitados, True/False se encontrou)
    def caminhoBusca(self, codigo):
        caminho = []    # lista dos códigos por onde a busca passou
        no = self.root  # começa pela raiz
        while no is not None:            # enquanto existir nó para olhar
            caminho.append(no.codigo)    # anota que passou por este nó
            if codigo == no.codigo:      # achou o código procurado
                return caminho, True     # devolve o caminho e "encontrou"
            elif codigo < no.codigo:     # código procurado é menor
                no = no.left             # desce para a esquerda
            else:                        # código procurado é maior
                no = no.right            # desce para a direita
        return caminho, False            # chegou em lugar vazio: devolve o caminho e "não encontrou"

    # Retorna o nó de MENOR código a partir de um nó (é o nó mais à esquerda)
    def menor(self, no):
        while no.left is not None:  # enquanto existir alguém à esquerda
            no = no.left            # anda para a esquerda
        return no                   # o último da esquerda é o menor

    # -------------------------------------------------------------------------
    # REMOVER (os 3 casos da árvore binária de busca)
    # -------------------------------------------------------------------------

    # Remove um produto pelo código. Retorna True se removeu e False se não existia
    def remover(self, codigo):
        if self.buscar(codigo) is None:  # se o código não existe na árvore
            return False                 # não tem o que remover
        self.root = self.removerRecursivo(self.root, codigo)  # remove e atualiza a raiz (ela pode mudar)
        return True                                           # removeu com sucesso

    # Remove o código da subárvore que começa em "no" e devolve a nova raiz dessa subárvore
    def removerRecursivo(self, no, codigo):
        if no is None:  # chegou em lugar vazio
            return None  # nada para fazer aqui

        if codigo < no.codigo:  # o código está à esquerda
            no.left = self.removerRecursivo(no.left, codigo)    # remove da esquerda
            return no                                           # este nó continua no mesmo lugar
        if codigo > no.codigo:  # o código está à direita
            no.right = self.removerRecursivo(no.right, codigo)  # remove da direita
            return no                                           # este nó continua no mesmo lugar

        # Se chegou aqui, "no" é o nó que deve ser removido
        # CASO 1 (folha, sem filhos) e CASO 2 (só filho da direita):
        if no.left is None:   # não tem filho da esquerda
            return no.right   # o filho da direita sobe para o lugar dele (se for folha, sobe None)
        # CASO 2 (só filho da esquerda):
        if no.right is None:  # não tem filho da direita
            return no.left    # o filho da esquerda sobe para o lugar dele

        # CASO 3 (dois filhos): usa o SUCESSOR = o menor código do lado direito
        sucessor = self.menor(no.right)        # acha o sucessor
        no.codigo = sucessor.codigo            # copia os dados do sucessor para este nó
        no.nome = sucessor.nome                # (copia o nome)
        no.quantidade = sucessor.quantidade    # (copia a quantidade)
        no.preco = sucessor.preco              # (copia o preço)
        no.right = self.removerRecursivo(no.right, sucessor.codigo)  # apaga o sucessor original lá embaixo
        return no                              # este nó continua aqui, agora com os dados do sucessor

    # -------------------------------------------------------------------------
    # PERCURSOS (cada um devolve uma lista de nós na ordem em que foram visitados)
    # -------------------------------------------------------------------------

    # PRÉ-ORDEM: raiz, esquerda, direita
    def preOrdem(self, no, lista):
        if no is not None:                  # só visita se o nó existir
            lista.append(no)                # 1º visita a RAIZ (guarda na lista)
            self.preOrdem(no.left, lista)   # 2º percorre a ESQUERDA
            self.preOrdem(no.right, lista)  # 3º percorre a DIREITA
        return lista                        # devolve a lista preenchida

    # EM-ORDEM: esquerda, raiz, direita -> sai em ordem CRESCENTE de código
    def emOrdem(self, no, lista):
        if no is not None:                  # só visita se o nó existir
            self.emOrdem(no.left, lista)    # 1º percorre a ESQUERDA (códigos menores)
            lista.append(no)                # 2º visita a RAIZ
            self.emOrdem(no.right, lista)   # 3º percorre a DIREITA (códigos maiores)
        return lista                        # devolve a lista preenchida

    # PÓS-ORDEM: esquerda, direita, raiz
    def posOrdem(self, no, lista):
        if no is not None:                  # só visita se o nó existir
            self.posOrdem(no.left, lista)   # 1º percorre a ESQUERDA
            self.posOrdem(no.right, lista)  # 2º percorre a DIREITA
            lista.append(no)                # 3º visita a RAIZ por último
        return lista                        # devolve a lista preenchida

    # VALOR TOTAL DO ESTOQUE usando PÓS-ORDEM:
    # primeiro calcula o valor dos filhos, depois soma o valor do próprio nó
    def valorTotal(self, no):
        if no is None:                              # nó vazio não vale nada
            return 0                                # devolve zero
        esquerda = self.valorTotal(no.left)         # 1º valor de tudo que está à esquerda
        direita = self.valorTotal(no.right)         # 2º valor de tudo que está à direita
        valorDoNo = no.quantidade * no.preco        # 3º valor deste produto (quantidade x preço)
        return esquerda + direita + valorDoNo       # soma tudo e devolve para o nó pai

    # -------------------------------------------------------------------------
    # DESENHO DA ÁRVORE (texto no formato DOT, que a página transforma em desenho)
    # -------------------------------------------------------------------------

    # Monta o desenho percorrendo a árvore em PRÉ-ORDEM (desenha o pai antes dos filhos)
    # "destaque" = lista de códigos que devem ficar vermelhos (o caminho de uma busca)
    def desenho(self, destaque=()):
        linhas = ["digraph {", "node [shape=circle, style=filled, fillcolor=lightblue, fixedsize=true, width=1, fontsize=11];"]  # início do desenho (todos os círculos do mesmo tamanho)
        self.desenharNo(self.root, linhas, destaque)  # desenha todos os nós a partir da raiz
        linhas.append("}")                            # fim do desenho
        return "\n".join(linhas)                      # junta tudo em um texto só

    # Desenha um nó e as ligações com os filhos dele
    def desenharNo(self, no, linhas, destaque):
        if no is None:  # nó vazio: não desenha nada
            return      # sai da função
        cor = "salmon" if no.codigo in destaque else "lightblue"  # vermelho se está no caminho, azul se não
        linhas.append(f'{no.codigo} [label="{no.codigo}\\n{no.nome}", fillcolor={cor}];')  # desenha o nó com código e nome
        # Liga o nó a cada filho. Filho vazio vira um ponto invisível para manter esquerda/direita no lugar
        for lado, filho in (("e", no.left), ("d", no.right)):  # olha o filho esquerdo ("e") e o direito ("d")
            if filho is not None:                              # se o filho existe
                noCaminho = no.codigo in destaque and filho.codigo in destaque  # a seta faz parte do caminho?
                estilo = " [color=red, penwidth=3]" if noCaminho else ""        # seta grossa e vermelha se fizer
                linhas.append(f"{no.codigo} -> {filho.codigo}{estilo};")        # desenha a seta pai -> filho
            elif no.left is not None or no.right is not None:  # se falta só um dos filhos
                linhas.append(f'vazio{no.codigo}{lado} [style=invis];')     # cria um ponto invisível
                linhas.append(f"{no.codigo} -> vazio{no.codigo}{lado} [style=invis];")  # seta invisível até ele
        self.desenharNo(no.left, linhas, destaque)   # desenha a subárvore da esquerda
        self.desenharNo(no.right, linhas, destaque)  # desenha a subárvore da direita
