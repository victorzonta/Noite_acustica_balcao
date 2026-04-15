import streamlit as st
from supabase import create_client, Client
from datetime import datetime

st.set_page_config(page_title="Pedidos - Atendente", page_icon="🧾", layout="centered")

@st.cache_resource
def get_supabase() -> Client:
    url = st.secrets["SUPABASE_URL"]
    key = st.secrets["SUPABASE_KEY"]
    return create_client(url, key)

supabase = get_supabase()

CARDAPIO = [
    "Hambúrguer",
    "X-Burger",
    "Batata",
    "Refrigerante",
    "Suco",
    "Água",
    "Pastel",
    "Cachorro-quente"
]

def buscar_proximo_numero() -> int:
    resposta = (
        supabase.table("pedidos")
        .select("numero")
        .order("numero", desc=True)
        .limit(1)
        .execute()
    )

    if resposta.data:
        return resposta.data[0]["numero"] + 1
    return 1

def criar_pedido(nome_cliente: str, itens: list[dict]):
    numero = buscar_proximo_numero()

    pedido_resp = (
        supabase.table("pedidos")
        .insert({
            "numero": numero,
            "nome_cliente": nome_cliente,
            "status": "recebido"
        })
        .execute()
    )

    pedido_id = pedido_resp.data[0]["id"]

    itens_para_salvar = []
    for item in itens:
        itens_para_salvar.append({
            "pedido_id": pedido_id,
            "item_nome": item["item_nome"],
            "quantidade": item["quantidade"]
        })

    if itens_para_salvar:
        supabase.table("itens_pedido").insert(itens_para_salvar).execute()

    return numero

st.title("🧾 Registro de Pedidos")
st.caption("Tela do atendente")

with st.form("form_pedido"):
    nome_cliente = st.text_input("Nome do cliente", placeholder="Ex.: Rico")

    st.subheader("Itens do pedido")

    itens_selecionados = []

    for item in CARDAPIO:
        col1, col2 = st.columns([3, 1])
        with col1:
            marcado = st.checkbox(item, key=f"check_{item}")
        with col2:
            qtd = st.number_input(
                f"Qtd {item}",
                min_value=1,
                max_value=20,
                value=1,
                step=1,
                key=f"qtd_{item}",
                label_visibility="collapsed"
            )

        if marcado:
            itens_selecionados.append({
                "item_nome": item,
                "quantidade": int(qtd)
            })

    enviar = st.form_submit_button("Salvar pedido")

if enviar:
    if not itens_selecionados:
        st.error("Selecione pelo menos 1 item.")
    else:
        try:
            numero = criar_pedido(nome_cliente, itens_selecionados)
            st.success(f"Pedido #{numero} criado com sucesso.")
        except Exception as e:
            st.error(f"Erro ao salvar pedido: {e}")
