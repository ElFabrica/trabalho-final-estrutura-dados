"""
Central de Entregas — Painel de Despacho (versão Streamlit)
-------------------------------------------------------------
Mesma lógica de deque (double-ended queue) da versão HTML/Flask,
agora reescrita em Python puro com collections.deque e
st.session_state — sem precisar de back-end separado.

Arquivo único — não depende de pasta .streamlit/ nem de config externo.

Para rodar:
    pip install streamlit
    streamlit run app.py
"""

import html
from collections import deque
from datetime import datetime

import streamlit as st

st.set_page_config(page_title="Central de Entregas", page_icon="🚚", layout="centered")

# ---------------------------------------------------------------
# Estado da aplicação
# ---------------------------------------------------------------
if "fila" not in st.session_state:
    st.session_state.fila = deque()          # a estrutura de dados em si
if "historico" not in st.session_state:
    st.session_state.historico = []
if "log" not in st.session_state:
    st.session_state.log = []
if "next_id" not in st.session_state:
    st.session_state.next_id = 1
if "erro" not in st.session_state:
    st.session_state.erro = None


def add_log(texto: str) -> None:
    hora = datetime.now().strftime("%H:%M:%S")
    st.session_state.log.insert(0, (hora, texto))


def cb_despachar(posicao: str) -> None:
    cliente = st.session_state.cliente_input.strip()
    destino = st.session_state.destino_input.strip()
    if not cliente or not destino:
        st.session_state.erro = "Informe cliente e destino."
        return

    entrega = {"id": st.session_state.next_id, "cliente": cliente, "destino": destino}
    st.session_state.next_id += 1

    if posicao == "inicio":
        st.session_state.fila.appendleft(entrega)
        add_log(f'push_front → Doca A recebe "{cliente}" ({destino})')
    else:
        st.session_state.fila.append(entrega)
        add_log(f'push_back → Doca B recebe "{cliente}" ({destino})')

    st.session_state.cliente_input = ""
    st.session_state.destino_input = ""
    st.session_state.erro = None


def cb_liberar(posicao: str) -> None:
    if not st.session_state.fila:
        return
    if posicao == "inicio":
        entrega = st.session_state.fila.popleft()
        add_log(f'pop_front → Doca A libera "{entrega["cliente"]}" — ENTREGUE')
    else:
        entrega = st.session_state.fila.pop()
        add_log(f'pop_back → Doca B libera "{entrega["cliente"]}" — ENTREGUE')

    entrega["status"] = "entregue"
    entrega["finalizada_em"] = datetime.now().strftime("%d/%m %H:%M:%S")
    st.session_state.historico.append(entrega)


# ---------------------------------------------------------------
# Estilo — paleta de painel de despacho (asfalto / laranja / pista)
# ---------------------------------------------------------------
st.markdown(
    """
    <style>
      :root{
        --asphalt:#1B1D1F; --line:#E7E3DA; --muted:#76726A; --paper:#FAF8F4;
        --caution:#FF6A1A; --lane:#F2C12E; --ok:#2F8F5B; --ok-soft:#E4F3EA;
      }
      .stApp{background:var(--paper);}
      .block-container{max-width:760px; padding-top:1.5rem;}

      /* botões nativos do Streamlit pintados na paleta do painel */
      .stButton button[kind="primary"]{
        background-color:var(--caution); border-color:var(--caution); color:#fff;
      }
      .stButton button[kind="primary"]:hover{filter:brightness(1.1);}
      .stButton button[kind="secondary"]{
        background-color:#fff; border-color:var(--line); color:var(--asphalt);
      }
      .stButton button[kind="secondary"]:hover{border-color:var(--ok); color:var(--ok);}
      .stTextInput input{border-color:var(--line);}
      .stTextInput input:focus{border-color:var(--caution); box-shadow:0 0 0 1px var(--caution);}

      .dock-header{background:var(--asphalt); color:#F4F1E8; border-radius:12px;
        padding:24px 26px; margin-bottom:22px;}
      .status-chip{display:inline-flex; align-items:center; gap:7px; font-size:11px;
        letter-spacing:.08em; text-transform:uppercase; color:#B7B3A8; font-weight:600; margin-bottom:12px;}
      .status-dot{width:7px; height:7px; border-radius:50%; background:#3FB67A;
        box-shadow:0 0 0 0 rgba(63,182,122,.5); animation:pulse 2s infinite;}
      @keyframes pulse{0%{box-shadow:0 0 0 0 rgba(63,182,122,.5);}
        70%{box-shadow:0 0 0 6px rgba(63,182,122,0);} 100%{box-shadow:0 0 0 0 rgba(63,182,122,0);}}
      .eyebrow{font-size:11px; letter-spacing:.14em; text-transform:uppercase; color:var(--caution);
        font-weight:700; margin:0 0 6px;}
      .dock-header h1{font-size:26px; font-weight:700; text-transform:uppercase; letter-spacing:.01em;
        margin:0 0 8px; color:#fff;}
      .dock-header p{color:#C7C3B8; font-size:13px; margin:0; max-width:460px; line-height:1.5;}
      .tech-tag{display:inline-block; margin-top:12px; font-family:'JetBrains Mono',monospace; font-size:10.5px;
        color:var(--lane); background:rgba(242,193,46,.12); border:1px solid rgba(242,193,46,.3);
        padding:4px 9px; border-radius:5px;}

      .sec-title{font-size:12.5px; text-transform:uppercase; letter-spacing:.07em; color:var(--muted);
        font-weight:700; margin:0 0 4px; display:flex; align-items:center;}
      .sec-title::before{content:''; display:inline-block; width:9px; height:9px; background:var(--caution);
        border-radius:2px; margin-right:8px;}
      .sec-desc{font-size:12px; color:var(--muted); margin:0 0 12px;}
      .hint{font-size:11px; color:var(--muted); font-family:'JetBrains Mono',monospace; margin-top:6px;}

      .dock-labels{display:flex; justify-content:space-between; margin-bottom:10px;}
      .dock-sign{font-family:'JetBrains Mono',monospace; font-size:10.5px; font-weight:700;
        letter-spacing:.05em; text-transform:uppercase; background:var(--asphalt); color:var(--lane);
        padding:5px 10px; border-radius:4px;}

      .deque-track{display:flex; align-items:center; min-height:96px; overflow-x:auto; padding:4px 2px;}
      .lane-seg{flex-shrink:0; width:18px; height:0; border-top:3px dashed var(--lane); margin:0 2px;}
      .item{flex-shrink:0; min-width:130px; background:#fff; border:1.5px dashed var(--line);
        border-radius:8px; padding:12px 14px 11px; position:relative;}
      .item .code{font-family:'JetBrains Mono',monospace; font-size:11px; font-weight:700; color:var(--caution);}
      .item .pos-pill{position:absolute; top:8px; right:8px; font-size:9px; font-family:'JetBrains Mono',monospace;
        font-weight:700; letter-spacing:.03em; background:var(--asphalt); color:var(--lane);
        padding:2px 6px; border-radius:9px;}
      .item .nome{font-size:13.5px; font-weight:700; margin-top:9px; white-space:nowrap; overflow:hidden;
        text-overflow:ellipsis; max-width:150px;}
      .item .end{font-size:11px; color:var(--muted); margin-top:2px; white-space:nowrap; overflow:hidden;
        text-overflow:ellipsis; max-width:150px;}
      .item .status-pill{display:inline-block; margin-top:8px; font-size:9px; font-weight:700;
        letter-spacing:.04em; text-transform:uppercase; padding:2px 7px; border-radius:9px;
        background:#EEEBE3; color:var(--muted);}
      .empty-deque{color:var(--muted); font-size:13px; border:1.5px dashed var(--line); border-radius:9px;
        padding:22px; text-align:center; width:100%;}

      .repr{background:var(--asphalt); color:#E8E4D8; border-radius:9px; padding:14px 16px;
        font-size:12.5px; font-family:'JetBrains Mono',monospace; overflow-x:auto; white-space:nowrap;}
      .repr .k{color:var(--lane);}

      .hist{list-style:none; margin:0; padding:0; max-height:220px; overflow-y:auto;}
      .hist li{display:flex; gap:10px; padding:9px 0; border-bottom:1px solid var(--line); font-size:12.5px;}
      .hist li:last-child{border-bottom:none;}
      .hist-dot{width:8px; height:8px; border-radius:50%; background:var(--ok); margin-top:5px; flex-shrink:0;}
      .hist-code{font-family:'JetBrains Mono',monospace; font-weight:700; font-size:12px;}
      .hist-status{font-size:9px; font-weight:700; letter-spacing:.04em; text-transform:uppercase;
        color:var(--ok); background:var(--ok-soft); padding:2px 7px; border-radius:9px; margin-left:6px;}
      .hist-meta{color:var(--muted); margin-top:3px;}

      .term{background:var(--asphalt); border-radius:9px; padding:12px 14px; max-height:170px; overflow-y:auto;}
      .term ul{list-style:none; margin:0; padding:0; display:flex; flex-direction:column; gap:7px;}
      .term li{font-size:11.5px; color:#C9C5B8; display:flex; gap:8px; font-family:'JetBrains Mono',monospace;}
      .term li .t{color:var(--lane); flex-shrink:0;}
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------
# Cabeçalho
# ---------------------------------------------------------------
st.markdown(
    """
    <div class="dock-header">
      <div class="status-chip"><span class="status-dot"></span>Sistema em operação</div>
      <p class="eyebrow">Painel de despacho</p>
      <h1>Central de Entregas</h1>
      <p>Carregamento e liberação pelas duas extremidades da fila — Doca A (início) e Doca B (fim).</p>
      <span class="tech-tag">estrutura de dados: deque · double-ended queue</span>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------
# Registrar nova entrega
# ---------------------------------------------------------------
with st.container(border=True):
    st.markdown('<div class="sec-title">Registrar nova entrega</div>', unsafe_allow_html=True)
    st.markdown('<p class="sec-desc">A entrega pode ser despachada por qualquer uma das docas.</p>', unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    c1.text_input("Nome do cliente", key="cliente_input", placeholder="Nome do cliente", label_visibility="collapsed")
    c2.text_input("Endereço de destino", key="destino_input", placeholder="Endereço de destino", label_visibility="collapsed")

    if st.session_state.erro:
        st.warning(st.session_state.erro)

    b1, b2 = st.columns(2)
    b1.button("Despachar → Doca A", type="primary", use_container_width=True,
              on_click=cb_despachar, args=("inicio",))
    b2.button("Despachar → Doca B", use_container_width=True,
              on_click=cb_despachar, args=("fim",))
    st.markdown('<p class="hint">Doca A insere no início da fila (push_front) · Doca B insere no fim (push_back)</p>', unsafe_allow_html=True)

# ---------------------------------------------------------------
# Fila de carregamento
# ---------------------------------------------------------------
with st.container(border=True):
    st.markdown('<div class="sec-title">Fila de carregamento</div>', unsafe_allow_html=True)
    st.markdown('<p class="sec-desc">Entregas aguardando liberação, na ordem em que serão despachadas.</p>', unsafe_allow_html=True)
    st.markdown('<div class="dock-labels"><span class="dock-sign">Doca A · início</span><span class="dock-sign">Doca B · fim</span></div>', unsafe_allow_html=True)

    fila = list(st.session_state.fila)
    if not fila:
        st.markdown('<div class="deque-track"><div class="empty-deque">Nenhuma entrega na fila</div></div>', unsafe_allow_html=True)
    else:
        n = len(fila)
        cards = []
        for i, d in enumerate(fila):
            if n == 1:
                tag = "ÚNICA"
            elif i == 0:
                tag = "DOCA A"
            elif i == n - 1:
                tag = "DOCA B"
            else:
                tag = f"pos {i}"
            cards.append(
                f'''<div class="item">
                  <div class="pos-pill">{tag}</div>
                  <div class="code">ENT-{d["id"]:04d}</div>
                  <div class="nome">{html.escape(d["cliente"])}</div>
                  <div class="end">→ {html.escape(d["destino"])}</div>
                  <div class="status-pill">Na fila</div>
                </div>'''
            )
        track = '<span class="lane-seg"></span>'.join(cards)
        st.markdown(f'<div class="deque-track">{track}</div>', unsafe_allow_html=True)

    vazio = len(st.session_state.fila) == 0
    p1, p2 = st.columns(2)
    p1.button("Liberar Doca A", use_container_width=True, disabled=vazio,
              on_click=cb_liberar, args=("inicio",))
    p2.button("Liberar Doca B", use_container_width=True, disabled=vazio,
              on_click=cb_liberar, args=("fim",))
    st.markdown('<p class="hint">Liberar remove a entrega da fila e marca como entregue (pop_front / pop_back)</p>', unsafe_allow_html=True)

# ---------------------------------------------------------------
# Manifesto interno (representação do deque)
# ---------------------------------------------------------------
with st.container(border=True):
    st.markdown('<div class="sec-title">Manifesto interno</div>', unsafe_allow_html=True)
    st.markdown('<p class="sec-desc">Representação do deque em memória, atualizada a cada operação.</p>', unsafe_allow_html=True)
    arr = ", ".join(f'"{d["cliente"]}"' for d in st.session_state.fila)
    st.markdown(
        f'<div class="repr"><span class="k">deque</span> = [{arr}]  '
        f'<span class="k">// tamanho: {len(st.session_state.fila)}</span></div>',
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------------
# Entregas concluídas
# ---------------------------------------------------------------
with st.container(border=True):
    st.markdown('<div class="sec-title">Entregas concluídas</div>', unsafe_allow_html=True)
    if not st.session_state.historico:
        st.markdown('<p style="color:var(--muted); font-size:12.5px;">Nenhuma entrega concluída ainda.</p>', unsafe_allow_html=True)
    else:
        rows = []
        for e in reversed(st.session_state.historico):
            rows.append(
                f'''<li>
                  <span class="hist-dot"></span>
                  <span style="flex:1;">
                    <span class="hist-code">ENT-{e["id"]:04d}</span>
                    <span class="hist-status">{e["status"].upper()}</span>
                    <div class="hist-meta">{html.escape(e["cliente"])} → {html.escape(e["destino"])} · finalizada em {e["finalizada_em"]}</div>
                  </span>
                </li>'''
            )
        st.markdown(f'<ul class="hist">{"".join(rows)}</ul>', unsafe_allow_html=True)

# ---------------------------------------------------------------
# Registro de operações
# ---------------------------------------------------------------
with st.container(border=True):
    st.markdown('<div class="sec-title">Registro de operações</div>', unsafe_allow_html=True)
    if not st.session_state.log:
        st.markdown('<p style="color:var(--muted); font-size:11.5px; font-family:\'JetBrains Mono\',monospace;">Nenhuma operação realizada ainda.</p>', unsafe_allow_html=True)
    else:
        rows = "".join(f'<li><span class="t">{h}</span><span>{html.escape(t)}</span></li>' for h, t in st.session_state.log)
        st.markdown(f'<div class="term"><ul>{rows}</ul></div>', unsafe_allow_html=True)

st.caption("Atividade acadêmica — controle de entregas com deque (collections.deque), implementado em Streamlit.")
