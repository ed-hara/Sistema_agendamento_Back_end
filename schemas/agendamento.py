from pydantic import BaseModel, Field, validator
from typing import Optional, List, Union
from datetime import date, time, datetime
import re
from models.agendamento import Agendamento


class AgendamentoSchema(BaseModel):
    """
    Schema para criação de um novo agendamento.

    Define como um novo agendamento deve ser representado na API,
    incluindo validações para os campos obrigatórios.
    """
    nome: str = Field(..., min_length=2, max_length=200,
                      description="Nome completo do paciente")
    cpf: str = Field(...,
                     description="CPF do paciente (formato: 000.000.000-00)")
    rua: str = Field(..., min_length=2, max_length=200,
                     description="Nome da rua")
    numero: Union[str, int] = Field(..., description="Número da residência")
    cidade: str = Field(..., min_length=2, max_length=100,
                        description="Cidade")
    estado: str = Field(..., min_length=2, max_length=2,
                        description="Estado (UF) - 2 caracteres")
    cep: str = Field(..., description="CEP (formato: 00000-000)")
    telefone: str = Field(..., description="Telefone de contato")
    data: str = Field(...,
                      description="Data da consulta (formato: YYYY-MM-DD)")
    hora: str = Field(..., description="Horário da consulta (formato: HH:MM)")
    procedimento: str = Field(..., min_length=2,
                              max_length=300, description="Tipo de procedimento")
    observacao: Optional[str] = Field(
        None, max_length=1000, description="Observações adicionais")

    @validator('cpf')
    def validar_cpf(cls, v):
        """
        Valida o formato do CPF.

        Args:
            v (str): CPF a ser validado

        Returns:
            str: CPF validado

        Raises:
            ValueError: Se o CPF não estiver no formato correto
        """
        # Remove caracteres não numéricos
        cpf_numeros = re.sub(r'[^0-9]', '', v)

        # Verifica se tem 11 dígitos
        if len(cpf_numeros) != 11:
            raise ValueError('CPF deve ter 11 dígitos')

        # Verifica se não são todos os dígitos iguais
        if cpf_numeros == cpf_numeros[0] * 11:
            raise ValueError('CPF inválido')

        # Validação do algoritmo do CPF
        def calcular_digito(cpf, posicoes):
            soma = sum(int(cpf[i]) * posicoes[i] for i in range(len(posicoes)))
            resto = soma % 11
            return 0 if resto < 2 else 11 - resto

        # Valida primeiro dígito
        if int(cpf_numeros[9]) != calcular_digito(cpf_numeros, list(range(10, 1, -1))):
            raise ValueError('CPF inválido')

        # Valida segundo dígito
        if int(cpf_numeros[10]) != calcular_digito(cpf_numeros, list(range(11, 1, -1))):
            raise ValueError('CPF inválido')

        return v

    @validator('cep')
    def validar_cep(cls, v):
        """
        Valida o formato do CEP.

        Args:
            v (str): CEP a ser validado

        Returns:
            str: CEP validado

        Raises:
            ValueError: Se o CEP não estiver no formato correto
        """
        # Remove caracteres não numéricos
        cep_numeros = re.sub(r'[^0-9]', '', v)

        # Verifica se tem 8 dígitos
        if len(cep_numeros) != 8:
            raise ValueError('CEP deve ter 8 dígitos')

        return v

    @validator('telefone')
    def validar_telefone(cls, v):
        """
        Valida o formato do telefone.

        Args:
            v (str): Telefone a ser validado

        Returns:
            str: Telefone validado

        Raises:
            ValueError: Se o telefone não estiver no formato correto
        """
        # Remove caracteres não numéricos
        telefone_numeros = re.sub(r'[^0-9]', '', v)

        # Verifica se tem 10 ou 11 dígitos (com ou sem DDD)
        if len(telefone_numeros) not in [10, 11]:
            raise ValueError('Telefone deve ter 10 ou 11 dígitos')

        return v

    @validator('data')
    def validar_data(cls, v):
        """
        Valida o formato da data.

        Args:
            v (str): Data a ser validada

        Returns:
            str: Data validada

        Raises:
            ValueError: Se a data não estiver no formato correto
        """
        try:
            # Tenta converter para date
            datetime.strptime(v, '%Y-%m-%d').date()
            return v
        except ValueError:
            raise ValueError('Data deve estar no formato YYYY-MM-DD')

    @validator('hora')
    def validar_hora(cls, v):
        """
        Valida o formato da hora.

        Args:
            v (str): Hora a ser validada

        Returns:
            str: Hora validada

        Raises:
            ValueError: Se a hora não estiver no formato correto
        """
        try:
            # Tenta converter para time
            datetime.strptime(v, '%H:%M').time()
            return v
        except ValueError:
            raise ValueError('Hora deve estar no formato HH:MM')

    @validator('numero')
    def validar_numero(cls, v):
        """
        Converte o número para string se necessário e valida.

        Args:
            v: Número a ser convertido (pode ser int ou str)

        Returns:
            str: Número como string

        Raises:
            ValueError: Se o número não for válido
        """
        # Converte para string se for inteiro
        if isinstance(v, int):
            numero_str = str(v)
        elif isinstance(v, str):
            numero_str = v
        else:
            raise ValueError('Número deve ser uma string ou inteiro válido')

        # Valida o tamanho
        if len(numero_str) < 1 or len(numero_str) > 10:
            raise ValueError('Número deve ter entre 1 e 10 caracteres')

        return numero_str

    @validator('estado')
    def validar_estado(cls, v):
        """
        Valida o estado (UF).

        Args:
            v (str): Estado a ser validado

        Returns:
            str: Estado validado

        Raises:
            ValueError: Se o estado não for válido
        """
        estados_validos = [
            'AC', 'AL', 'AP', 'AM', 'BA', 'CE', 'DF', 'ES', 'GO', 'MA',
            'MT', 'MS', 'MG', 'PA', 'PB', 'PR', 'PE', 'PI', 'RJ', 'RN',
            'RS', 'RO', 'RR', 'SC', 'SP', 'SE', 'TO'
        ]

        if v.upper() not in estados_validos:
            raise ValueError('Estado deve ser uma UF válida (ex: SP, RJ, MG)')

        return v.upper()


class AgendamentoViewSchema(BaseModel):
    """
    Schema para visualização de um agendamento.

    Define como um agendamento deve ser retornado pela API,
    incluindo todos os campos e informações formatadas.
    """
    id: int = Field(..., description="ID único do agendamento")
    nome: str = Field(..., description="Nome completo do paciente")
    cpf: str = Field(..., description="CPF do paciente")
    rua: str = Field(..., description="Nome da rua")
    numero: str = Field(..., description="Número da residência")
    cidade: str = Field(..., description="Cidade")
    estado: str = Field(..., description="Estado (UF)")
    cep: str = Field(..., description="CEP")
    telefone: str = Field(..., description="Telefone de contato")
    data: str = Field(..., description="Data da consulta")
    hora: str = Field(..., description="Horário da consulta")
    procedimento: str = Field(..., description="Tipo de procedimento")
    observacao: Optional[str] = Field(
        None, description="Observações adicionais")
    data_criacao: str = Field(...,
                              description="Data de criação do agendamento")


class AgendamentoBuscaPorIDSchema(BaseModel):
    """
    Schema para busca de agendamento por ID.

    Define como deve ser a estrutura para buscar um agendamento
    pelo seu ID único.
    """
    id: int = Field(..., description="ID do agendamento a ser buscado")


class AgendamentoBuscaPorCPFSchema(BaseModel):
    """
    Schema para busca de agendamentos por CPF.

    Define como deve ser a estrutura para buscar agendamentos
    pelo CPF do paciente.
    """
    cpf: str = Field(..., description="CPF do paciente")


class AgendamentoBuscaPorDataSchema(BaseModel):
    """
    Schema para busca de agendamentos por data.

    Define como deve ser a estrutura para buscar agendamentos
    por uma data específica.
    """
    data: str = Field(..., description="Data para busca (formato: YYYY-MM-DD)")


class ListagemAgendamentosSchema(BaseModel):
    """
    Schema para listagem de agendamentos.

    Define como uma listagem de agendamentos será retornada.
    """
    agendamentos: List[AgendamentoViewSchema]


class AgendamentoDelSchema(BaseModel):
    """
    Schema para resposta de remoção de agendamento.

    Define como deve ser a estrutura do dado retornado após
    uma requisição de remoção.
    """
    message: str = Field(..., description="Mensagem de confirmação")
    id: int = Field(..., description="ID do agendamento removido")


def apresenta_agendamentos(agendamentos: List[Agendamento]):
    """
    Retorna uma representação dos agendamentos seguindo o schema definido em
    ListagemAgendamentosSchema.

    Args:
        agendamentos (List[Agendamento]): Lista de agendamentos

    Returns:
        dict: Dicionário com a listagem de agendamentos
    """
    result = []
    for agendamento in agendamentos:
        result.append({
            "id": agendamento.id,
            "nome": agendamento.nome,
            "cpf": agendamento.cpf,
            "rua": agendamento.rua,
            "numero": agendamento.numero,
            "cidade": agendamento.cidade,
            "estado": agendamento.estado,
            "cep": agendamento.cep,
            "telefone": agendamento.telefone,
            "data": agendamento.data.strftime('%Y-%m-%d') if agendamento.data else None,
            "hora": agendamento.hora.strftime('%H:%M') if agendamento.hora else None,
            "procedimento": agendamento.procedimento,
            "observacao": agendamento.observacao,
            "data_criacao": agendamento.data_criacao.strftime('%Y-%m-%d %H:%M:%S') if agendamento.data_criacao else None
        })

    return {"agendamentos": result}


def apresenta_agendamento(agendamento: Agendamento):
    """
    Retorna uma representação do agendamento seguindo o schema definido em
    AgendamentoViewSchema.

    Args:
        agendamento (Agendamento): Agendamento a ser representado

    Returns:
        dict: Dicionário com os dados do agendamento
    """
    return {
        "id": agendamento.id,
        "nome": agendamento.nome,
        "cpf": agendamento.cpf,
        "rua": agendamento.rua,
        "numero": agendamento.numero,
        "cidade": agendamento.cidade,
        "estado": agendamento.estado,
        "cep": agendamento.cep,
        "telefone": agendamento.telefone,
        "data": agendamento.data.strftime('%Y-%m-%d') if agendamento.data else None,
        "hora": agendamento.hora.strftime('%H:%M') if agendamento.hora else None,
        "procedimento": agendamento.procedimento,
        "observacao": agendamento.observacao,
        "data_criacao": agendamento.data_criacao.strftime('%Y-%m-%d %H:%M:%S') if agendamento.data_criacao else None
    }
