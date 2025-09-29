from sqlalchemy import Column, String, Integer, DateTime, Date, Time, UniqueConstraint
from sqlalchemy.orm import relationship
from datetime import datetime, date, time
from typing import Union

from models import Base


class Agendamento(Base):
    """
    Modelo para representar um agendamento de consulta dentária.

    Este modelo armazena todas as informações necessárias para um agendamento
    em uma clínica dentária, incluindo dados pessoais do paciente, endereço,
    contato e detalhes da consulta.
    """

    # Nome da tabela no banco de dados
    __tablename__ = 'agendamentos'

    # Chave primária
    id = Column("pk_agendamento", Integer, primary_key=True)

    # Dados pessoais do paciente
    nome = Column(String(200), nullable=False)  # Nome completo do paciente
    # CPF com formatação (000.000.000-00)
    cpf = Column(String(14), nullable=False)

    # Dados de endereço
    rua = Column(String(200), nullable=False)   # Nome da rua
    numero = Column(String(10), nullable=False)  # Número da residência
    cidade = Column(String(100), nullable=False)  # Cidade
    estado = Column(String(2), nullable=False)  # Estado (UF) - 2 caracteres
    # CEP com formatação (00000-000)
    cep = Column(String(9), nullable=False)

    # Dados de contato
    telefone = Column(String(15), nullable=False)  # Telefone com formatação

    # Dados da consulta
    data = Column(Date, nullable=False)         # Data da consulta
    hora = Column(Time, nullable=False)         # Horário da consulta
    procedimento = Column(String(300), nullable=False)  # Tipo de procedimento
    # Observações adicionais (opcional)
    observacao = Column(String(1000))

    # Data de criação do agendamento
    data_criacao = Column(DateTime, default=datetime.now())

    # Constraint de unicidade para evitar agendamentos duplicados no mesmo horário
    __table_args__ = (UniqueConstraint(
        "data", "hora", name="agendamento_unique_horario"),)

    def __init__(self, nome: str, cpf: str, rua: str, numero: str, cidade: str,
                 estado: str, cep: str, telefone: str, data: Union[date, str],
                 hora: Union[time, str], procedimento: str, observacao: str = None,
                 data_criacao: Union[DateTime, None] = None):
        """
        Cria um novo Agendamento.

        Args:
            nome (str): Nome completo do paciente
            cpf (str): CPF do paciente (formato: 000.000.000-00)
            rua (str): Nome da rua
            numero (str): Número da residência
            cidade (str): Cidade
            estado (str): Estado (UF) - 2 caracteres
            cep (str): CEP (formato: 00000-000)
            telefone (str): Telefone de contato
            data (Union[date, str]): Data da consulta
            hora (Union[time, str]): Horário da consulta
            procedimento (str): Tipo de procedimento a ser realizado
            observacao (str, optional): Observações adicionais
            data_criacao (Union[DateTime, None], optional): Data de criação do agendamento
        """
        self.nome = nome
        self.cpf = cpf
        self.rua = rua
        self.numero = numero
        self.cidade = cidade
        self.estado = estado
        self.cep = cep
        self.telefone = telefone

        # Conversão de string para date se necessário
        if isinstance(data, str):
            self.data = datetime.strptime(data, '%Y-%m-%d').date()
        else:
            self.data = data

        # Conversão de string para time se necessário
        if isinstance(hora, str):
            self.hora = datetime.strptime(hora, '%H:%M').time()
        else:
            self.hora = hora

        self.procedimento = procedimento
        self.observacao = observacao

        # Se não for informada, será a data exata da inserção no banco
        if data_criacao:
            self.data_criacao = data_criacao

    def to_dict(self):
        """
        Retorna a representação em dicionário do Objeto Agendamento.

        Returns:
            dict: Dicionário com todos os dados do agendamento
        """
        return {
            "id": self.id,
            "nome": self.nome,
            "cpf": self.cpf,
            "rua": self.rua,
            "numero": self.numero,
            "cidade": self.cidade,
            "estado": self.estado,
            "cep": self.cep,
            "telefone": self.telefone,
            "data": self.data.strftime('%Y-%m-%d') if self.data else None,
            "hora": self.hora.strftime('%H:%M') if self.hora else None,
            "procedimento": self.procedimento,
            "observacao": self.observacao,
            "data_criacao": self.data_criacao.strftime('%Y-%m-%d %H:%M:%S') if self.data_criacao else None
        }

    def __repr__(self):
        """
        Retorna uma representação do Agendamento em forma de texto.

        Returns:
            str: Representação textual do agendamento
        """
        return f"Agendamento(id={self.id}, nome='{self.nome}', data={self.data}, hora={self.hora}, procedimento='{self.procedimento}')"

    def get_endereco_completo(self):
        """
        Retorna o endereço completo formatado.

        Returns:
            str: Endereço completo formatado
        """
        return f"{self.rua}, {self.numero} - {self.cidade}/{self.estado} - CEP: {self.cep}"

    def get_data_hora_formatada(self):
        """
        Retorna a data e hora formatadas para exibição.

        Returns:
            str: Data e hora formatadas
        """
        if self.data and self.hora:
            return f"{self.data.strftime('%d/%m/%Y')} às {self.hora.strftime('%H:%M')}"
        return "Data/hora não definida"

    @staticmethod
    def converter_data(data_input):
        """
        Converte string para date se necessário.

        Args:
            data_input: String ou date

        Returns:
            date: Data convertida
        """
        if isinstance(data_input, str):
            return datetime.strptime(data_input, '%Y-%m-%d').date()
        return data_input

    @staticmethod
    def converter_hora(hora_input):
        """
        Converte string para time se necessário.

        Args:
            hora_input: String ou time

        Returns:
            time: Hora convertida
        """
        if isinstance(hora_input, str):
            return datetime.strptime(hora_input, '%H:%M').time()
        return hora_input
