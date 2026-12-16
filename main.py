from datetime import date, datetime
from repository import Repository
import streamlit as st
import matplotlib.pyplot as plt
import io

df = Repository().listarProdutosDataFrame()
repo = Repository()


def _para_date_ou_none(valor):
  if valor is None:
    return None
  if isinstance(valor, datetime):
    return valor.date()
  if isinstance(valor, date):
    return valor
  if isinstance(valor, str) and valor.strip():
    return datetime.strptime(valor.strip(), "%d/%m/%Y").date()
  return None


#STREAMLIT -----------------------------------------------------------------------------

st.set_page_config(
    page_title="Estoque de Produtos",
    page_icon=":package:",
    layout="centered",
    )

st.title("Gestão de Estoque de Produtos")

with st.container():
    st.write("---")
#-------------------------------------------------------------------
st.header("Edição do Estoque")

with st.form("form_adicionar_produto", clear_on_submit=True):
  # Linha 1: Nome e Quantidade
  col1, col2 = st.columns([2, 1])
  with col1:
    nome = st.text_input("Nome do produto", placeholder="Ex.: Arroz")
  with col2:
    quantidade = st.number_input(
        "Quantidade", min_value=0, step=1, value=1, format="%d"
    )

  col3, col4 = st.columns([1, 1])
  with col3:
    preco = st.number_input(
        "Preço (R$)", min_value=0.0, step=0.10, value=0.0, format="%.2f"
    )
  with col4:
    vvalidade_data = st.date_input(
        "Validade (opcional)",
        value=None,
        format="DD/MM/YYYY",
    )

    enviado = st.form_submit_button("Adicionar Produto", use_container_width=True)

  if enviado:
    nomeLimpo = nome.strip()
    validadeLimpa = vvalidade_data
    if not nomeLimpo:
      st.error("Por favor, informe o nome do produto.")
    else:
        validadeFinal = None
        if validadeLimpa:
            try:
                datetime.strptime(validadeLimpa, "%d/%m/%Y")
                validadeFinal = validadeLimpa
            except ValueError:
                st.error("Formato de data inválido. Por favor, use o formato DD/MM/YYYY.")
                validadeFinal = None

        st.write("Debug validade:", repr(validadeFinal))
        criado = repo.adicionarProduto(
          nome = nomeLimpo,
          quantidade = int(quantidade),
          preço = float(preco),
          validade = validadeFinal,
            )
        if criado is None:
            st.warning(
            f"Já existe um produto com o nome '{nomeLimpo}' no estoque."
        )
        else:
            st.success(f"'{nomeLimpo}' adicionado com sucesso!")
            st.rerun()


st.write("---")
st.header("Remover Produto")

if not repo.produtos:
  st.info("Não há produtos cadastrados no estoque para remover.")
else:
  # Monta as opções exibindo ID, Nome e Quantidade para facilitar a escolha
  opcoes_ids = [p.id for p in repo.produtos]

  def formatar_produto(prod_id: int) -> str:
    prod = repo.buscarProduto(prod_id)
    if not prod:
      return f"ID {prod_id}"
    return (
        f"ID {prod.id} — {prod.nome} (Qtd: {prod.quantidade} | R$"
        f" {prod.preço:.2f})"
    )

  id_selecionado = st.selectbox(
      "Selecione o produto que deseja remover",
      options=opcoes_ids,
      format_func=formatar_produto,
      key="select_produto_deletar",
  )

  # Se o user mudar a seleção no selectbox vaik limpar qualquer confirmação pendente
  if (
      "confirmar_delete_id" in st.session_state
      and st.session_state["confirmar_delete_id"] != id_selecionado
  ):
    st.session_state["confirmar_delete_id"] = None

  if st.button("Deletar produto", type="secondary"):
    st.session_state["confirmar_delete_id"] = id_selecionado

  #Confirmação
  if st.session_state.get("confirmar_delete_id") == id_selecionado:
    prod_alvo = repo.buscarProduto(id_selecionado)
    if prod_alvo:
      st.warning(
          f"**Você tem certeza?** Deseja realmente excluir o produto "
          f"**'{prod_alvo.nome}'** (ID: `{prod_alvo.id}`) do estoque?"
      )

      col_conf, col_canc = st.columns([1, 1])
      with col_conf:
        if st.button(
            "Sim, confirmar exclusão",
            type="primary",
            use_container_width=True,
            key="btn_confirmar_delete",
        ):
          removido = repo.deletarProduto(prod_alvo.id)
          st.session_state["confirmar_delete_id"] = None
          if removido:
            st.success(f"Produto '{prod_alvo.nome}' removido com sucesso!")
            st.rerun()
          else:
            st.error("Não foi possível remover o produto.")

      with col_canc:
        if st.button(
            "Cancelar",
            use_container_width=True,
            key="btn_cancelar_delete",
        ):
          st.session_state["confirmar_delete_id"] = None
          st.rerun()



st.write("---")
st.header("Alterar Produto")

if not repo.produtos:
  st.info("Não há produtos cadastrados no estoque para alterar.")
else:
  opcoes_ids = [p.id for p in repo.produtos]

  def formatar_produto_alterar(prod_id: int) -> str:
    prod = repo.buscarProduto(prod_id)
    if not prod:
      return f"ID {prod_id}"
    val_str = (
        prod.validade.strftime("%d/%m/%Y")
        if getattr(prod, "validade", None) is not None
        else "Sem validade"
    )
    return (
        f"ID {prod.id} — {prod.nome} (Qtd: {prod.quantidade} | R$"
        f" {prod.preço:.2f} | Val: {val_str})"
    )

  id_alt = st.selectbox(
      "Selecione o produto que deseja alterar",
      options=opcoes_ids,
      format_func=formatar_produto_alterar,
      key="select_produto_alterar",
  )

  prod_atual = repo.buscarProduto(id_alt)

  if prod_atual:
  # Checkbox fora do form para liberar/bloquear a data imediatamente
    val_atual_dt = _para_date_ou_none(getattr(prod_atual, "validade", None))

    col_check_alt, col_data_alt = st.columns([1, 2])
  with col_check_alt:
    st.write("")
    manter_validade = st.checkbox(
        "Possui validade?",
        value=val_atual_dt is not None,
        key=f"chk_val_alt_{prod_atual.id}",
    )
  with col_data_alt:
    nova_data_val = st.date_input(
        "Nova data de validade",
        value=val_atual_dt,
        disabled=not manter_validade,
        format="DD/MM/YYYY",
        key=f"dt_val_alt_{prod_atual.id}",
    )

    with st.form(f"form_alterar_produto_{prod_atual.id}"):
      novo_nome = st.text_input("Nome do produto", value=prod_atual.nome)

      col_q, col_p = st.columns(2)
      with col_q:
        nova_qtd = st.number_input(
            "Quantidade",
            min_value=0,
            step=1,
            value=int(prod_atual.quantidade),
            format="%d",
        )
      with col_p:
        novo_preco = st.number_input(
            "Preço (R$)",
            min_value=0.0,
            step=0.10,
            value=float(prod_atual.preço),
            format="%.2f",
        )

      salvar_alt = st.form_submit_button(
          "Salvar alterações", use_container_width=True
      )

      if salvar_alt:
        nome_limpo = novo_nome.strip()
        if not nome_limpo:
          st.error("O nome do produto não pode ficar vazio.")
        else:
          prod_atual.alterarNome(nome_limpo)
          prod_atual.alterarQuantidade(int(nova_qtd))
          prod_atual.preço = float(novo_preco)

          if manter_validade and nova_data_val is not None:
            prod_atual.alterarValidade(nova_data_val.strftime("%d/%m/%Y"))
          else:
            prod_atual.alterarValidade(None)

          # Use salvarEmJson() ou salvar_em_json() conforme o nome no seu Repository
          repo.salvarEmJson()
          st.success(f"Produto '{prod_atual.nome}' atualizado com sucesso!")
          st.rerun()


#-----------------------------------------------------------
with st.container():
    st.write("---")

st.header("Visualização do Estoque")

st.subheader("planilha de produtos")
st.dataframe(
    df,
    #df é o arquivo dataframe usado
    hide_index=True,
    #Esconde a coluna de numeração do dataframe (ja tem o ID do produto)
    use_container_width=True,
    #Permite que o dataframe se ajuste a largura da tela
    column_config={
        "id": st.column_config.NumberColumn("ID", width="small"),
        "nome": st.column_config.TextColumn("Produto"),
        "quantidade": st.column_config.NumberColumn("Qtd.", format="%d"),
        "preço": st.column_config.NumberColumn("Preço (R$)",format="R$ %.2f"),  # Formata com 2 casas decimais)
        "validade": st.column_config.TextColumn("Validade"),
    },
    )

with st.expander("Gráficos"):
    with st.container():
        st.write("---")
        st.subheader("Gráfico de Produtos por preços")
        if len(repo.produtos) > 0:
            fig = repo.graficoProdutosPorPreços()
            if fig is not None:
                st.pyplot(fig)
                plt.close(fig)
            else:
                st.warning("A função do gráfico não retornou uma figura (`fig`).")
        else:
            st.info("Nenhum produto cadastrado para gerar o gráfico.")

    with st.container():
        st.write("---")
        st.subheader("Gráfico de Produto por Quantidade")
        if len(repo.produtos) > 0:
            fig = repo.graficoProdutosPorQuantidade()
            if fig is not None:
                st.pyplot(fig)
                plt.close(fig)
            else:
                st.warning("A função do gráfico não retornou uma figura (`fig`).")
        else:
            st.info("Nenhum produto cadastrado para gerar o gráfico.")

    with st.container():
        st.write("---")        
        st.subheader("Participação Percentual no Estoque")
        if len(repo.produtos) > 0:
          fig_pct = repo.graficoParticipacaoPercentualEstoque()
          if fig_pct is not None:
            buf = io.BytesIO()
            fig_pct.savefig(buf, format="png", transparent=True, dpi=200)
            buf.seek(0)
            st.image(buf)
            plt.close(fig_pct)
          else:
            st.info("As quantidades em estoque estão zeradas para calcular percentuais.")
        else:
          st.info("Nenhum produto cadastrado para gerar o gráfico.")

    with st.container():
        st.write("---")
        st.subheader("Produtos por Situação de Validade")
        if len(repo.produtos) > 0:
          fig_val = repo.graficoStatusValidade()
          if fig_val is not None:
            buf = io.BytesIO()
            fig_val.savefig(buf, format="png", transparent=True, dpi=200)
            buf.seek(0)
            st.image(buf)
            plt.close(fig_val)
          else:
            st.info("Nenhum produto cadastrado para gerar o gráfico.")
        else:
         st.info("Nenhum produto cadastrado para gerar o gráfico.")

#TESTES -----------------------------------------
repo = Repository()
repo.adicionarProduto("Produto Teste", 10, 9.99)
repo.adicionarProduto("Banana", 7, 9)
repo.adicionarProduto("Maçã", 5, 7)
repo.exibirTabulate()

#-----------------------------------------------