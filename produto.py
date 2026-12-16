from datetime import date, datetime


class Produto():
  contador_id = 0
  def __init__(self, nome:str, quantidade:int = 0, preço: float = 0, validade:str = None, id = None):
    self.nome = nome
    self.quantidade = quantidade
    self.preço = preço
    self.validade = validade
    if not validade:
      self.validade = None
    elif isinstance(validade, datetime):
      self.validade = validade.date()
    elif isinstance(validade, date):
      self.validade = validade
    else:
      self.validade = datetime.strptime(validade, "%d/%m/%Y").date()
##Contador de ID
    if id == None:
      Produto.contador_id += 1
      self.id = Produto.contador_id
    else:
      self.id = id
      if id > Produto.contador_id:
        Produto.contador_id = id

##Exibição da classe Produto
  def __repr__(self):
        return f"Produto(nome='{self.nome}', preço=R$ {self.preço:.2f}, quantidade = '{self.quantidade}', validade = '{self.validade}', id = '{self.id}')"

##Transforma para dict
  def to_dict(self):

    if isinstance(self.validade, (datetime, date)):
      validadeStr = self.validade.strftime("%d/%m/%Y")
    else:
      validadeStr = None
    return {
            "id": self.id,
            "nome": self.nome,
            "quantidade": self.quantidade,
            "preço": self.preço,
            "validade": validadeStr
        }



  ##Transforma dict em classe produto
  #classmethod faz com que o primeiro argumento seja da classe especifica
  @classmethod
  def from_dict(cls, dados: dict):
        return cls(
            id=dados["id"],
            nome=dados["nome"],
            quantidade=dados["quantidade"],
            preço=dados["preço"],
            validade=dados["validade"]
        )






  def alterarNome(self, nomenovo:str):
    '''
        Altera o nome de um produto já registrado.
    '''
    self.nome = nomenovo

  def alterarQuantidade(self, quantidade:int):
    '''
        Altera a quantidade de um produto já registrado.
    '''
    self.quantidade = quantidade

  def alterarValidade(self, data:str):
    '''
        Alter a data de validade do produto
    '''
    if not data:
      self.validade = None
    else:
      self.validade = datetime.strptime(data, "%d/%m/%Y").date()




  def consultarId(self):
    '''
        Consulta o ID de um produto já registrado.
    '''
    return (f"{self.id}")

  def consultarPreço(self):
    '''
        Consulta o Preço de um produto já registrado.
    '''
    return (f"{self.preço}")

  def consultarNome(self):
    '''
        Consulta o Nome de um produto já registrado.
    '''
    return (f"{self.nome}")

  def consultarValidade(self):
    '''
        Consulta a validade de um produto já registrado.
        True: válido
        False: vencido
    '''
    hoje = datetime.now().date()
    if self.validade == None:
      return True
    elif self.validade < hoje:
      return False
    else:
      return True

  def calcularVencimento(self):
    '''
        Calcula quantos dias falta para vencimento
        False: vencido
        True: na validade, mas sem prazo

    '''
    if self.validade == None:
      return True
    hoje = datetime.now().date()
    tempo = (self.validade - hoje).days
    if not self.consultarValidade():
      return False
    if tempo > 0:
      return tempo