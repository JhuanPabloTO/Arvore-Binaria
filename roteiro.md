# Roteiro da apresentação (cerca de 5 minutos)

## 1. O problema (30 s)
"Uma loja precisa achar produtos rápido pelo código, listar o estoque em ordem e saber quanto vale o estoque.
Usei uma **Árvore Binária de Busca**, em que o código do produto é a chave."

## 2. A regra da árvore (30 s)
- Código **menor** que o nó vai para a **esquerda**, código **maior** vai para a **direita**.
- Em cada passo, a busca descarta metade da árvore. Numa árvore equilibrada, isso é muito mais rápido que olhar um por um.
- Código repetido é **recusado**: árvore de busca não tem chave duplicada.

## 3. Demonstração na página
1. **Mostrar o desenho**: a raiz é 50, à esquerda estão os menores e à direita os maiores.
2. **Cadastrar** o código 65: mostrar que ele desce 50 → 70 → 60 e entra à direita do 60.
3. **Buscar** o 40: o caminho é 50 → 30 → 40.
4. **Percursos** (aba "Percursos"):
   - **Pré-ordem** (raiz, esquerda, direita): mostra a estrutura. Reinserindo nessa ordem, a árvore fica igual.
   - **Em-ordem** (esquerda, raiz, direita): sai **ordenado** por código, como um relatório.
   - **Pós-ordem** (esquerda, direita, raiz): calcula o **valor total**. Cada nó soma o valor dos filhos antes do seu.
5. **Remover**, os 3 casos:
   - **Folha** (ex: 20): só apaga.
   - **Um filho** (ex: 60 depois de inserir o 65): o filho sobe para o lugar dele.
   - **Dois filhos** (ex: 50): copia o **sucessor** (o menor código da direita) para o lugar e apaga o sucessor lá embaixo.
6. **Fechar e abrir de novo**: os dados continuam lá, porque estão no MySQL.

## 4. Como o MySQL entra (30 s)
- A **árvore** fica na memória e faz a busca, a ordenação e os percursos.
- O **MySQL** guarda os dados para não perder ao fechar o programa.
- Ao abrir, o programa lê a tabela **na ordem de cadastro** (`ORDER BY id`) e reinsere na árvore.

## Perguntas prováveis do professor

**Por que carregar do banco pela ordem de cadastro e não por código?**
Se inserir 10, 20, 30, 40... em ordem crescente, cada um vai para a direita do anterior e a árvore vira uma **linha reta**.
Aí a busca fica lenta como uma lista. A ordem de cadastro mantém o formato original.

**Qual a complexidade da busca?**
O(h), em que h é a altura da árvore. Equilibrada, h ≈ log₂(n), então é O(log n). No pior caso (árvore em linha), é O(n).

**Por que não dá para alterar o código do produto?**
O código é a chave. Mudar a chave tiraria o nó do lugar certo na árvore.
O certo seria remover e cadastrar de novo.

**O que é o `st.session_state`?**
O Streamlit roda o arquivo inteiro de novo a cada clique. O `session_state` é a memória que guarda a árvore entre um clique e outro, para ela não ser recriada toda vez.

**Por que a senha do banco não está no GitHub?**
Ela fica em `config_db.py`, que está no `.gitignore`. No GitHub só vai o modelo `config_db_exemplo.py`.

**Depois de remover um nó com dois filhos e reabrir o programa, a árvore pode ficar com outro formato. Por quê?**
Na memória, o sucessor subiu para o lugar do nó removido. Ao reabrir, a árvore é remontada pela ordem de cadastro dos produtos que sobraram, e essa ordem pode gerar outro formato.
Os dados e a regra esquerda/direita continuam corretos.
