from flask_openapi3 import OpenAPI, Info, Tag
from flask import redirect, request, jsonify
from urllib.parse import unquote

from sqlalchemy.exc import IntegrityError

from models import Session, Agendamento, get_session
from logger import logger
from schemas import *
from flask_cors import CORS

info = Info(title="Sistema de Agendamento - Clínica Dentária", version="1.0.0")
app = OpenAPI(__name__, info=info)

# Configuração robusta de CORS
CORS(app,
     origins=["*"],  # Permite todas as origens
     methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],  # Métodos permitidos
     allow_headers=["Content-Type", "Authorization",
                    "Accept"],  # Headers permitidos
     supports_credentials=True)  # Suporte a credenciais

# definindo tags
home_tag = Tag(name="Documentação",
               description="Seleção de documentação: Swagger, Redoc ou RapiDoc")
agendamento_tag = Tag(
    name="Agendamento", description="Adição, visualização, atualização e remoção de agendamentos")


@app.get('/', tags=[home_tag])
def home():
    """Redireciona para /openapi, tela que permite a escolha do estilo de documentação.
    """
    return redirect('/openapi')


# Decorator para adicionar headers CORS
def add_cors_headers(response):
    """Adiciona headers CORS à resposta.
    """
    response.headers['Access-Control-Allow-Origin'] = '*'
    response.headers['Access-Control-Allow-Methods'] = 'GET, POST, PUT, DELETE, OPTIONS'
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type, Authorization, Accept'
    response.headers['Access-Control-Allow-Credentials'] = 'true'
    return response

# Aplicar headers CORS a todas as respostas


@app.after_request
def after_request(response):
    return add_cors_headers(response)


# ==================== ROTAS DO SISTEMA DE AGENDAMENTO ====================

@app.post('/agendamento', tags=[agendamento_tag],
          responses={"200": AgendamentoViewSchema, "409": ErrorSchema, "400": ErrorSchema})
def add_agendamento(form: AgendamentoSchema):
    """
    Adiciona um novo agendamento à base de dados.

    Cria um novo agendamento com todas as informações do paciente e da consulta.
    Valida se não há conflito de horário e se todos os dados estão corretos.

    Returns:
        dict: Representação do agendamento criado
    """
    logger.info(f"Adicionando agendamento para: '{form.nome}'")

    try:
        # Usando context manager para gerenciar a sessão
        with get_session() as session:
            # Verificando se já existe agendamento no mesmo horário
            agendamento_existente = session.query(Agendamento).filter(
                Agendamento.data == form.data,
                Agendamento.hora == form.hora
            ).first()

            if agendamento_existente:
                error_msg = "Já existe um agendamento neste horário"
                logger.warning(f"Erro ao adicionar agendamento: {error_msg}")
                return {"message": error_msg}, 409

            # Criando o agendamento
            agendamento = Agendamento(
                nome=form.nome,
                cpf=form.cpf,
                rua=form.rua,
                numero=form.numero,
                cidade=form.cidade,
                estado=form.estado,
                cep=form.cep,
                telefone=form.telefone,
                data=form.data,
                hora=form.hora,
                procedimento=form.procedimento,
                observacao=form.observacao
            )

            # Adicionando agendamento
            session.add(agendamento)
            # O commit é feito automaticamente pelo context manager

            logger.info(f"Agendamento adicionado: {agendamento}")
            return apresenta_agendamento(agendamento), 200

    except IntegrityError as e:
        error_msg = "Erro de integridade ao adicionar agendamento"
        logger.warning(
            f"Erro ao adicionar agendamento '{form.nome}', {error_msg}")
        return {"message": error_msg}, 409

    except Exception as e:
        error_msg = "Não foi possível salvar o agendamento"
        logger.warning(
            f"Erro ao adicionar agendamento '{form.nome}', {error_msg}: {str(e)}")
        return {"message": error_msg}, 400


@app.get('/agendamentos', tags=[agendamento_tag],
         responses={"200": ListagemAgendamentosSchema, "404": ErrorSchema})
def get_agendamentos():
    """
    Faz a busca por todos os agendamentos cadastrados.

    Retorna uma listagem completa de todos os agendamentos na base de dados,
    ordenados por data e hora.

    Returns:
        dict: Lista de agendamentos
    """
    logger.info("Coletando agendamentos")

    try:
        # Usando context manager para gerenciar a sessão
        with get_session() as session:
            # Fazendo a busca ordenada por data e hora
            agendamentos = session.query(Agendamento).order_by(
                Agendamento.data, Agendamento.hora
            ).all()

            if not agendamentos:
                return {"agendamentos": []}, 200
            else:
                logger.info(f"{len(agendamentos)} agendamentos encontrados")
                return apresenta_agendamentos(agendamentos), 200

    except Exception as e:
        error_msg = "Erro ao buscar agendamentos"
        logger.warning(f"Erro ao buscar agendamentos: {str(e)}")
        return {"message": error_msg}, 400


@app.get('/agendamento', tags=[agendamento_tag],
         responses={"200": AgendamentoViewSchema, "404": ErrorSchema})
def get_agendamento(query: AgendamentoBuscaPorIDSchema):
    """
    Faz a busca por um agendamento específico pelo ID.

    Args:
        query: Schema com o ID do agendamento

    Returns:
        dict: Dados do agendamento encontrado
    """
    agendamento_id = query.id
    logger.info(f"Coletando dados sobre agendamento #{agendamento_id}")

    try:
        # Usando context manager para gerenciar a sessão
        with get_session() as session:
            # Fazendo a busca
            agendamento = session.query(Agendamento).filter(
                Agendamento.id == agendamento_id
            ).first()

            if not agendamento:
                error_msg = "Agendamento não encontrado"
                logger.warning(
                    f"Erro ao buscar agendamento '{agendamento_id}', {error_msg}")
                return {"message": error_msg}, 404
            else:
                logger.info(f"Agendamento encontrado: {agendamento}")
                return apresenta_agendamento(agendamento), 200

    except Exception as e:
        error_msg = "Erro ao buscar agendamento"
        logger.warning(
            f"Erro ao buscar agendamento '{agendamento_id}': {str(e)}")
        return {"message": error_msg}, 400


@app.get('/agendamentos/cpf', tags=[agendamento_tag],
         responses={"200": ListagemAgendamentosSchema, "404": ErrorSchema})
def get_agendamentos_por_cpf(query: AgendamentoBuscaPorCPFSchema):
    """
    Busca agendamentos por CPF do paciente.

    Args:
        query: Schema com o CPF do paciente

    Returns:
        dict: Lista de agendamentos do paciente
    """
    cpf = query.cpf
    logger.info(f"Buscando agendamentos para CPF: {cpf}")

    try:
        # Usando context manager para gerenciar a sessão
        with get_session() as session:
            # Fazendo a busca
            agendamentos = session.query(Agendamento).filter(
                Agendamento.cpf == cpf
            ).order_by(Agendamento.data, Agendamento.hora).all()

            if not agendamentos:
                return {"agendamentos": []}, 200
            else:
                logger.info(
                    f"{len(agendamentos)} agendamentos encontrados para CPF {cpf}")
                return apresenta_agendamentos(agendamentos), 200

    except Exception as e:
        error_msg = "Erro ao buscar agendamentos por CPF"
        logger.warning(
            f"Erro ao buscar agendamentos por CPF '{cpf}': {str(e)}")
        return {"message": error_msg}, 400


@app.get('/agendamentos/data', tags=[agendamento_tag],
         responses={"200": ListagemAgendamentosSchema, "404": ErrorSchema})
def get_agendamentos_por_data(query: AgendamentoBuscaPorDataSchema):
    """
    Busca agendamentos por data específica.

    Args:
        query: Schema com a data para busca

    Returns:
        dict: Lista de agendamentos na data especificada
    """
    data_busca = query.data
    logger.info(f"Buscando agendamentos para data: {data_busca}")

    try:
        # Usando context manager para gerenciar a sessão
        with get_session() as session:
            # Fazendo a busca
            agendamentos = session.query(Agendamento).filter(
                Agendamento.data == data_busca
            ).order_by(Agendamento.hora).all()

            if not agendamentos:
                return {"agendamentos": []}, 200
            else:
                logger.info(
                    f"{len(agendamentos)} agendamentos encontrados para data {data_busca}")
                return apresenta_agendamentos(agendamentos), 200

    except Exception as e:
        error_msg = "Erro ao buscar agendamentos por data"
        logger.warning(
            f"Erro ao buscar agendamentos por data '{data_busca}': {str(e)}")
        return {"message": error_msg}, 400


@app.put('/agendamento', tags=[agendamento_tag],
         responses={"200": AgendamentoViewSchema, "404": ErrorSchema, "400": ErrorSchema})
def update_agendamento(query: AgendamentoBuscaPorIDSchema, form: AgendamentoSchema):
    """
    Atualiza um agendamento existente.

    Args:
        query: Schema com o ID do agendamento
        form: Schema com os novos dados do agendamento

    Returns:
        dict: Dados do agendamento atualizado
    """
    agendamento_id = query.id
    logger.info(f"Atualizando agendamento #{agendamento_id}")

    try:
        # Usando context manager para gerenciar a sessão
        with get_session() as session:
            # Buscando o agendamento
            agendamento = session.query(Agendamento).filter(
                Agendamento.id == agendamento_id
            ).first()

            if not agendamento:
                error_msg = "Agendamento não encontrado"
                logger.warning(
                    f"Erro ao atualizar agendamento '{agendamento_id}', {error_msg}")
                return {"message": error_msg}, 404

            # Verificando se há conflito de horário (excluindo o próprio agendamento)
            agendamento_existente = session.query(Agendamento).filter(
                Agendamento.data == form.data,
                Agendamento.hora == form.hora,
                Agendamento.id != agendamento_id
            ).first()

            if agendamento_existente:
                error_msg = "Já existe outro agendamento neste horário"
                logger.warning(f"Erro ao atualizar agendamento: {error_msg}")
                return {"message": error_msg}, 409

            # Atualizando os dados
            agendamento.nome = form.nome
            agendamento.cpf = form.cpf
            agendamento.rua = form.rua
            agendamento.numero = form.numero
            agendamento.cidade = form.cidade
            agendamento.estado = form.estado
            agendamento.cep = form.cep
            agendamento.telefone = form.telefone
            # Usando métodos de conversão para data e hora
            agendamento.data = Agendamento.converter_data(form.data)
            agendamento.hora = Agendamento.converter_hora(form.hora)
            agendamento.procedimento = form.procedimento
            agendamento.observacao = form.observacao

            # O commit é feito automaticamente pelo context manager

            logger.info(f"Agendamento atualizado: {agendamento}")
            return apresenta_agendamento(agendamento), 200

    except Exception as e:
        error_msg = "Erro ao atualizar agendamento"
        logger.warning(
            f"Erro ao atualizar agendamento '{agendamento_id}': {str(e)}")
        return {"message": error_msg}, 400


@app.delete('/agendamento', tags=[agendamento_tag],
            responses={"200": AgendamentoDelSchema, "404": ErrorSchema})
def del_agendamento(query: AgendamentoBuscaPorIDSchema):
    """
    Remove um agendamento da base de dados.

    Args:
        query: Schema com o ID do agendamento

    Returns:
        dict: Confirmação da remoção
    """
    agendamento_id = query.id
    logger.info(f"Removendo agendamento #{agendamento_id}")

    try:
        # Usando context manager para gerenciar a sessão
        with get_session() as session:
            # Fazendo a remoção
            count = session.query(Agendamento).filter(
                Agendamento.id == agendamento_id
            ).delete()
            # O commit é feito automaticamente pelo context manager

            if count:
                logger.info(f"Agendamento #{agendamento_id} removido")
                return {"message": "Agendamento removido com sucesso", "id": agendamento_id}, 200
            else:
                error_msg = "Agendamento não encontrado"
                logger.warning(
                    f"Erro ao remover agendamento #{agendamento_id}, {error_msg}")
                return {"message": error_msg}, 404

    except Exception as e:
        error_msg = "Erro ao remover agendamento"
        logger.warning(
            f"Erro ao remover agendamento #{agendamento_id}: {str(e)}")
        return {"message": error_msg}, 400


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
