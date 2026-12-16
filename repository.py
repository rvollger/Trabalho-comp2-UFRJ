from datetime import date, datetime
from numpy import prod
import seaborn as sns
import matplotlib.pyplot as plt
import pandas as pd
from produto import Produto
import json
import os

colunasProduto = ["id", "nome", "quantidade", "preço", "validade"]

class Repository():
  def __init__(self, arquivoJson: str = "produtos.json"):
    self.produtos = []
    self.arquivoJson = arquivoJson
    self.df = pd.DataFrame(columns=colunasProduto)
    self.carregar()


  def _sincronizar_df(self):
        '''
        Mantém self.df atualizado a partir de self.produtos.
        '''
        if self.produtos:
            self.df = pd.DataFrame([p.to_dict() for p in self.produtos])[colunasProduto]
        else:
            self.df = pd.DataFrame(columns=colunasProduto)

  def carregar(self):
    '''
      Carrega os dados do JSON para self.produtos e sincroniza self.df
    '''
    self.carregarDeJson()
    self._sincronizar_df()
    if self.produtos:
      Produto.contador_id = max(
        Produto.contador_id, max(p.id for p in self.produtos)
    )

  def adicionarProduto(self, nome:str, quantidade:int, preço:float, validade:str = None, id:int = None):
    '''
        Adiciona um produto ao estoque
    '''
    if self.encontrarProduto(nome=nome, id=id) == True:
        return None
    else:
      novoProduto = Produto(nome, quantidade, preço, validade, id)
      self.produtos.append(novoProduto)
      # print(f"'{nome}' adicionado com sucesso com o ID {novoProduto.id}")
      self.salvarEmJson()
      self._sincronizar_df()
      return novoProduto

  def listarProdutos(self):
    '''
        Lista todos produtos do estoque
    '''
    if self.produtos == []:
      print("Estoque vazio")
    else:
      for produto in self.produtos:
        print (produto)

  def buscarProduto(self, Id):
    '''
        Busca o produto pelo ID
    '''
    for produto in self.produtos:
      if produto.id == Id:
        return produto
    return None

  def deletarProduto(self, Id):
    '''
        Deleta o produto pelo ID
    '''
    produto = self.buscarProduto(Id)
    if produto:
      self.produtos.remove(produto)
     # print(f"Produto de id: {produto.id} removido com sucesso")
      self.salvarEmJson()
      self._sincronizar_df()
      return True
    else:
      # print(f"Produto não encontrado.")
      return False

  def encontrarProduto(self, nome:str = None, id:int = None):
      '''
          Verifica se o produto está no estoque, com base em nome ou id
          None: impossível verificar
      '''
      if not nome and id == None:
        return None
      for p in self.produtos:
        if id is not None and p.id == id:
          return True

        if nome is not None and p.nome == nome:
          return True
      return False

  #Manipulação DataFrame

  def salvarEmDataFrame(self):
        '''
            Salva os dados do DataFrame em um arquivo JSON.
        '''
        self.df.to_json(self.arquivoJson, orient="records", indent=4, force_ascii=False)

  def listarProdutosDataFrame(self):
        '''
            Retorna o DataFrame de produtos (ou imprime aviso se vazio).
        '''
        if self.df.empty:
            print("Estoque vazio.")
        return self.df

  #Graficos
  def graficoProdutosPorQuantidade(self):
    '''
        Grafico de barras dos produtos e suas respectivas quantidades
    '''
    nomes = [produto.nome for produto in self.produtos]
    quantidades = [produto.quantidade for produto in self.produtos]
    plt.style.use("dark_background")
    fig, ax = plt.subplots()
    fig.patch.set_alpha(0.0)
    ax.set_facecolor("none")
    sns.barplot(x=quantidades, y=nomes, ax=ax)
    ax.set_xlabel('Quantidade', color="#E6EDF3")
    ax.set_ylabel('Produtos', color="#E6EDF3")
    ax.set_title('Quantidade de Produtos no Estoque', color="#E6EDF3")
    fig.tight_layout()
    return fig

  def graficoProdutosPorPreços(self):
    '''
      Grafico de barras dos produtos e seus respectivos preços
    '''
    nomes = [produto.nome for produto in self.produtos]
    preços = [produto.preço for produto in self.produtos]
    plt.style.use("dark_background")
    fig, ax = plt.subplots()
    fig.patch.set_alpha(0.0)
    ax.set_facecolor("none")
    sns.barplot(x=preços, y=nomes, ax=ax)
    ax.set_xlabel("Preços", color="#E6EDF3")
    ax.set_ylabel("Produtos", color="#E6EDF3")
    ax.set_title("Produto por preços", color="#E6EDF3")
    fig.tight_layout()
    return fig
  
  def graficoParticipacaoPercentualEstoque(self):
    """
        Gráfico de rosca com a participação percentual de cada produto em unidades.
    """
    itens_validos = [
      (p.nome, p.quantidade) for p in self.produtos if p.quantidade > 0
    ]
    if not itens_validos:
      return None
    
    nomes = [nome for nome, _ in itens_validos]
    quantidades = [qtd for _, qtd in itens_validos]
    bg = "#0E1117"
    fg = "#FAFAFA"
    fig, ax = plt.subplots(facecolor=bg)
    ax.set_facecolor(bg)
    wedges, texts, autotexts = ax.pie(
      quantidades,
      labels=nomes,
      autopct="%1.1f%%",
      startangle=90,
      pctdistance=0.78,
      wedgeprops=dict(width=0.42, edgecolor=bg, linewidth=2),
      textprops=dict(color=fg),
    )
    for autotext in autotexts:
      autotext.set_color(fg)
      autotext.set_fontsize(9)
      autotext.set_weight("bold")
    ax.set_title("Participação Percentual no Estoque (Unidades)", color=fg, pad=14)
    ax.axis("equal")
    fig.tight_layout()
    return fig

  def graficoStatusValidade(self):
    """
        Gráfico de barras com a quantidade de produtos por faixa de validade.
    """
    if not self.produtos:
      return None

    hoje = datetime.now().date()
    contagens = {
      "Vencido": 0,
      "Até 7 dias": 0,
      "Até 30 dias": 0,
      "Acima de 30 dias": 0,
      "Sem validade": 0,
    }

    for prod in self.produtos:
      
      val = getattr(prod, "validade", None)
      if val is None:
        contagens["Sem validade"] += 1
        continue

      if isinstance(val, datetime):
        val_data = val.date()
      elif isinstance(val, date):
        val_data = val
      elif isinstance(val, str) and val.strip():
        val_data = datetime.strptime(val.strip(), "%d/%m/%Y").date()
      else:
        contagens["Sem validade"] += 1
        continue

      dias = (val_data - hoje).days
      if dias < 0:
        contagens["Vencido"] += 1
      elif dias <= 7:
        contagens["Até 7 dias"] += 1
      elif dias <= 30:
        contagens["Até 30 dias"] += 1
      else:
        contagens["Acima de 30 dias"] += 1

    categorias = list(contagens.keys())
    quantidades = list(contagens.values())

    plt.style.use("dark_background")
    fig, ax = plt.subplots()
    sns.barplot(x=categorias, y=quantidades, ax=ax)
    ax.set_xlabel("Situação da Validade")
    ax.set_ylabel("Quantidade de Produtos")
    ax.set_title("Produtos por Situação de Validade")
    ax.tick_params(axis="x", rotation=15)
    fig.tight_layout()
    return fig



  



  def exportarPlanilha(self, caminho: str = "produtos.xlsx"):
    '''
      Exporta a tabela de produtos para uma planilha Excel
    '''
    if self.df.empty:
        print("Estoque vazio.")
        return
    self.df.to_excel(caminho, index=False)
    print(f"Planilha salva em '{caminho}'.")
  def exibirTabulate(self):
     '''
        Exibe a tabela de produtos no console usando o formato Markdown.
      '''
     print(self.df.to_markdown(index=False))


##Manipulação JSON
  def salvarEmJson(self):
    '''
        Converte a lista de produtos em dict e salva no arquivo JSON
    '''
    dados = [produto.to_dict() for produto in self.produtos]
    with open(self.arquivoJson, "w", encoding="utf-8") as f:
      json.dump(dados, f, indent=4, ensure_ascii=False)

  def carregarDeJson(self):
    '''
      Lê os arquivos Json e reconstroi a lista produtos
    '''
    if not os.path.exists(self.arquivoJson):
            return
    try:
        with open(self.arquivoJson, "r", encoding="utf-8") as f:
                dados = json.load(f)
                self.produtos = [Produto.from_dict(item) for item in dados]
    except (json.JSONDecodeError, FileNotFoundError): #decodeError se estiver corrompido, fileNotFound caso nao encontre o arquivo
      self.produtos = []

