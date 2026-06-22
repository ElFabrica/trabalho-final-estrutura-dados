# Central de Entregas — Painel de Despacho

Aplicação acadêmica desenvolvida para a disciplina de Estrutura de Dados, que demonstra na prática o funcionamento de uma **fila de duas pontas (deque — double-ended queue)** através da simulação de um painel de despacho de entregas.

## 🎯 Problema que a aplicação tenta resolver

Em estruturas de dados, a **deque** é uma estrutura que permite inserção e remoção de elementos **em ambas as extremidades** (início e fim), diferente de uma fila tradicional (FIFO, que só insere no fim e remove no início) ou de uma pilha (LIFO, que só opera em uma ponta).

O desafio didático é: como visualizar de forma intuitiva as quatro operações fundamentais de uma deque?

- `push_front` (inserir no início)
- `push_back` (inserir no fim)
- `pop_front` (remover do início)
- `pop_back` (remover do fim)

Para tornar esse conceito mais tangível, a aplicação usa a analogia de um **centro de logística com duas docas de carregamento**:

- **Doca A** representa o **início** da fila → novas entregas despachadas por ela entram com `push_front`, e a liberação de uma entrega por ela executa `pop_front`.
- **Doca B** representa o **fim** da fila → despacho usa `push_back`, liberação usa `pop_back`.

À medida que o usuário interage com a interface (registrando e liberando entregas), o app exibe em tempo real:

- A fila atual, na ordem em que as entregas serão liberadas;
- A representação interna do `deque` em memória (como um array);
- O histórico de entregas já concluídas;
- Um log cronológico de todas as operações realizadas (`push_front`, `push_back`, `pop_front`, `pop_back`).

Ou seja, o problema resolvido não é um problema de negócio real, mas um **problema pedagógico**: tornar visível e interativo o comportamento de uma estrutura de dados que, de outra forma, seria abstrata.

> Nota: apesar do nome do repositório sugerir um projeto de "estrutura de dados" mais amplo, a implementação atual é **100% Python**, usando o framework **Streamlit** para a interface. Não há back-end separado, banco de dados ou camada front-end em React/Next.js — toda a lógica (incluindo a deque) e a renderização da UI vivem em um único arquivo: `streamlit_app.py`.

## 🧱 Tecnologias utilizadas

- **Python 3** — linguagem da aplicação
- **Streamlit** — framework que renderiza a interface web a partir do script Python
- **`collections.deque`** — estrutura de dados nativa do Python que sustenta toda a lógica da fila

Não há dependência de banco de dados (os dados existem apenas em memória, via `st.session_state`, e são perdidos ao reiniciar o servidor).

## ✅ Pré-requisitos

- [Python 3.9+](https://www.python.org/downloads/) instalado
- `pip` (gerenciador de pacotes do Python)

## 📦 Instalação

1. Clone o repositório:

   ```bash
   git clone https://github.com/ElFabrica/trabalho-final-estrutura-dados.git
   cd trabalho-final-estrutura-dados
   ```

2. (Recomendado) Crie e ative um ambiente virtual:

   ```bash
   python -m venv venv

   # Linux/macOS
   source venv/bin/activate

   # Windows
   venv\Scripts\activate
   ```

3. Instale o Streamlit:

   ```bash
   pip install streamlit
   ```

## ▶️ Executando localmente

Com o ambiente virtual ativado e o Streamlit instalado, rode:

```bash
streamlit run streamlit_app.py
```

O terminal exibirá um endereço local, geralmente:

```
Local URL: http://localhost:8501
```

Abra esse endereço no navegador para acessar a aplicação.

## 📂 Estrutura do projeto

```
trabalho-final-estrutura-dados/
└── streamlit_app.py   # arquivo único: lógica da deque + interface Streamlit
```

## 🕹️ Como usar a aplicação

1. Preencha **nome do cliente** e **endereço de destino**.
2. Clique em **"Despachar → Doca A"** (insere no início da fila) ou **"Despachar → Doca B"** (insere no fim).
3. Acompanhe a fila renderizada — a ordem reflete exatamente a ordem interna do `deque`.
4. Use **"Liberar Doca A"** ou **"Liberar Doca B"** para remover a entrega correspondente e marcá-la como entregue.
5. Acompanhe o **Manifesto interno** (representação do array) e o **Registro de operações** para ver cada `push`/`pop` sendo executado.

## ⚠️ Observação

Os dados são mantidos apenas em memória durante a sessão do Streamlit. Ao reiniciar o servidor (`Ctrl+C` e rodar novamente), a fila, o histórico e o log são zerados.
