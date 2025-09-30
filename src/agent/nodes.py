import json
import re
import logging
from typing import Callable
from .state import FullState
from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage
from retriever.tools import (
    ler_json_txt_do_s3,
    processar_transcricao_json,
    query_redshift
)
from utils.config import llm, bucket, AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY, REDSHIFT_DB, REDSHIFT_USER, REDSHIFT_PASSWORD, REDSHIFT_HOST

def gerar_avaliador(
    campo_id: str,
    descricao: str,
    peso: int,
    ligacao_id: str = "",
    ligacao_observacao: str = "",
    ligacao_subtabulacao: str = "",
    tabulacao_descricao: str = "",
    tipo_usuario: str = "",
    neotel_tipo_discador: str = ""
) -> Callable[[FullState], FullState]:
    from .state import PONTUACAO_ATIVO, PONTUACAO_RECEPTIVO

    def extrair_json_valido(resposta, campo_id, neotel_tipo_discador, limite=3):
        for tentativa in range(limite):
            try:
                json_match = re.search(r'\{.*\}', resposta.content, re.DOTALL)
                if json_match:
                    resultado = json.loads(json_match.group())
                    if resultado.get("status") not in ["Conforme", "Erro Grave"]:
                        resultado["status"] = "Erro Grave"
                else:
                    raise ValueError("JSON inválido")
                break
            except Exception as e:
                logging.warning(f"[WARN] Erro na tentativa {tentativa + 1} ao extrair JSON para '{campo_id}': {e}")
                resultado = {
                    "status": "Erro Grave",
                    "justificativa": resposta.content.strip()
                }
        peso = PONTUACAO_RECEPTIVO.get(campo_id, 0) if neotel_tipo_discador.upper() == "RECEPTIVO" else PONTUACAO_ATIVO.get(campo_id, 0)
        pontuacao = 0 if resultado.get("status") == "Conforme" else -peso
        resultado.update({"peso": peso, "pontuacao": pontuacao})
        return resultado

    def func(state: FullState) -> FullState:
        logging.info(f"[INFO] Avaliando item: {campo_id}")
        if campo_id == "abertura":
            transcricao_json = state.get("transcricao_json", {})
            segments = transcricao_json.get("segments") or transcricao_json.get("Segments", [])
            tempo_primeira_fala = None
            for segment in segments:
                speaker = segment.get("speaker", "").lower()
                if "atendente" in speaker or "agent" in speaker or "operador" in speaker:
                    tempo_primeira_fala = segment.get("start") or segment.get("Start", 0)
                    break
            if tempo_primeira_fala is not None:
                tempo_primeira_fala = float(tempo_primeira_fala)
                status = "Conforme" if tempo_primeira_fala <= 4.0 else "Erro Grave"
                justificativa = (
                    f"O atendente iniciou a conversa após {tempo_primeira_fala:.2f} segundos."
                    if status == "Conforme"
                    else f"O atendente demorou {tempo_primeira_fala:.2f} segundos para iniciar, ultrapassando o limite de 4s."
                )
            else:
                status = "Erro Grave"
                justificativa = "Não foi possível identificar o início da fala do atendente na transcrição."
            peso_final = PONTUACAO_RECEPTIVO.get(campo_id, 0) if neotel_tipo_discador.upper() == "RECEPTIVO" else PONTUACAO_ATIVO.get(campo_id, 0)
            pontuacao = 0 if status == "Conforme" else -peso_final
            resultado = {
                "status": status,
                "justificativa": justificativa,
                "peso": peso_final,
                "pontuacao": pontuacao
            }
        else:
            prompt = f"""
            Você é um auditor de qualidade de atendimento. A telefonista busca validar se o possível cliente tem um precatório que possa ser vendido para a empresa Pjus. Avalie a ligação com base no seguinte item do formulário:

            **Item**: {campo_id}
            **Descrição**: {descricao}

            **Instruções**:
            - Na transcrição, as falas são marcadas como 'Atendente' ou 'Cliente'. Foque apenas nas falas do 'Atendente' para avaliar este item, a menos que a descrição indique analisar o diálogo completo.
            - Ignore falas marcadas como 'Desconhecido' se possível, ou use o contexto para inferir.

            **Transcrição da ligação:**
            {state['transcricao']}

            Responda APENAS com um JSON válido no seguinte formato:
            {{
                "status": "Conforme" ou "Erro Grave",
                "justificativa": "...",
                "peso": int,
                "pontuacao": int
            }}
            """
            try:
                resposta = llm.invoke(prompt)
                resultado = extrair_json_valido(resposta, campo_id, neotel_tipo_discador)
            except Exception as e:
                logging.error(f"[ERROR] Erro ao avaliar '{campo_id}' para ligação {ligacao_id}: {e}")
                resultado = {
                    "status": "Erro Grave",
                    "justificativa": f"Falha ao processar o campo {campo_id}: {str(e)}",
                    "peso": peso,
                    "pontuacao": -peso
                }
        state["resultado"][campo_id] = resultado
        return state
    return func

def ler_transcricao_node(state: FullState) -> FullState:
    pasta = state["dados_redshift"].get("pasta")
    nome_arquivo = state["dados_redshift"].get("nome_arquivo")
    transcricao_json = ler_json_txt_do_s3(bucket, pasta, nome_arquivo)
    state["transcricao_json"] = transcricao_json
    return state

def inferir_speakers_node(state: FullState) -> FullState:
    logging.info("[INFO] Inferindo speakers na transcrição...")
    transcricao_json = state.get("transcricao_json", {})
    segments = transcricao_json.get("segments") or transcricao_json.get("Segments", [])
    if not segments:
        logging.warning("[WARN] Nenhum segmento encontrado para inferência de speakers.")
        return state
    texto_segmentos = "\n".join(
        f"[{seg.get('start', 0):.1f}s-{seg.get('end', 0):.1f}s] {seg.get('text', '')}"
        for seg in segments
    )
    tipo_discador = state["dados_redshift"].get("neotel_tipo_discador", "").upper()
    prompt = f"""
    Você é um assistente que identifica quem é o atendente e o cliente em uma transcrição de ligação telefônica.
    **Contexto**: Esta é uma ligação {'ativa' if tipo_discador == 'ATIVO' else 'receptiva'}.
    - Em ligações ativas, o atendente geralmente inicia, usa saudações formais, menciona a empresa (Pejus) e faz perguntas profissionais.
    - O cliente responde de forma mais casual, pode perguntar "De onde?" ou mencionar questões pessoais.
    - Nomes próprios (ex: 'Danieli' para atendente, 'Adalto' para cliente) são pistas importantes.

    **Transcrição**:
    {texto_segmentos}

    Para cada segmento, atribua um speaker: 'Atendente' ou 'Cliente'. Se não for claro, use 'Desconhecido'.
    Responda com um JSON no formato:
    [
        {{"id": 0, "speaker": "Atendente"}},
        {{"id": 1, "speaker": "Cliente"}},
        ...
    ]
    """
    try:
        resposta = llm.invoke(prompt)
        match = re.search(r'\[.*\]', resposta.content, re.DOTALL)
        if match:
            speakers = json.loads(match.group())
        else:
            logging.error("[ERROR] Falha ao extrair JSON de speakers.")
            speakers = [{"id": seg["id"], "speaker": "Desconhecido"} for seg in segments]
        for seg in segments:
            for speaker_info in speakers:
                if speaker_info["id"] == seg["id"]:
                    seg["speaker"] = speaker_info["speaker"]
                    break
        state["transcricao_json"] = transcricao_json
        logging.info("[SUCCESS] Speakers inferidos com sucesso.")
    except Exception as e:
        logging.error(f"[ERROR] Erro ao inferir speakers: {e}")
        for seg in segments:
            seg["speaker"] = "Desconhecido"
        state["transcricao_json"] = transcricao_json
    return state

def processar_transcricao_node(state: FullState) -> FullState:
    texto = processar_transcricao_json(state["transcricao_json"])
    state["transcricao"] = texto
    state["resultado"] = {}
    return state

def preparar_campos_sistemicos_node(state: FullState) -> FullState:
    state["campos_sistemicos"] = {
        "ligacao_id": state["dados_redshift"].get("ligacao_id", ""),
        "ligacao_observacao": state["dados_redshift"].get("ligacao_observacao", ""),
        "ligacao_subtabulacao": state["dados_redshift"].get("ligacao_subtabulacao", ""),
        "tabulacao_descricao": state["dados_redshift"].get("tabulacao_descricao", ""),
        "dw_tipo_usuario": state["dados_redshift"].get("dw_tipo_usuario", ""),
        "neotel_tipo_discador": state["dados_redshift"].get("neotel_tipo_discador", "")
    }
    return state

def avaliar_registros_sistemicos_node(state: FullState) -> FullState:
    logging.info("[INFO] Entrou no nó avaliar_registros_sistemicos_node")
    campos_sistemicos = state.get("campos_sistemicos", {})
    prompt = f"""
    Você é um auditor de qualidade.
    É importante registrarmos as tabulações, registro de máscara, e as demais informações que forem pertinentes para que nos próximos atendimentos o agente tenha insumos para proporcionar um atendimento assertivo e ágil.
    Com base na transcrição abaixo e no resultado dos itens anteriores, avalie se o agente preencheu corretamente os campos sistêmicos:

    **Objetivo**: Os registros sistêmicos devem conter tabulação e observação que representem de forma precisa e útil o conteúdo da conversa. O preenchimento do campo subtabulação não é obrigatório.
    
    **Transcrição da ligação:**
    {state['transcricao']}

    **Campos sistêmicos preenchidos:**
    - Observação: {campos_sistemicos.get("ligacao_observacao", "")}
    - Tabulação: {campos_sistemicos.get("tabulacao_descricao", "")}
    - Subtabulação: {campos_sistemicos.get("ligacao_subtabulacao", "")}

    **Resultado parcial dos critérios anteriores:**
    {json.dumps(state['resultado'], indent=2)}

    Responda apenas com um JSON válido no seguinte formato:
    {{
      "status": "Conforme" ou "Erro Grave",
      "justificativa": "Explique objetivamente por que os campos estão ou não adequados"
    }}
    """
    resposta = llm.invoke(prompt)
    try:
        match = re.search(r"\{.*\}", resposta.content, re.DOTALL)
        resultado = json.loads(match.group()) if match else {
            "status": "Erro Grave",
            "justificativa": resposta.content.strip()
        }
    except:
        resultado = {
            "status": "Erro Grave",
            "justificativa": resposta.content.strip()
        }
    resultado["peso"] = 5
    resultado["pontuacao"] = 0 if resultado["status"] == "Conforme" else -resultado["peso"]
    state["resultado"]["registros_sistemicos"] = resultado
    logging.info("⬅️ Saiu do nó avaliar_registros_sistemicos_node")
    return state

def avaliar_contexto_ligacao_node(state: FullState) -> FullState:
    logging.info(f"📋 Avaliando item: contexto_ligacao")
    prompt = f"""
    Você é um auditor de qualidade de atendimento. A telefonista busca iniciar uma conversa com o cliente.
    Verifique simplesmente se a ligação foi atendida, se a telefonista conseguiu conversar com o cliente, se o cliente não quis conversar, se a ligação foi para a caixa-postal ou se a ligação caiu sem nenhuma conversa.

    **Objetivo**: Entender o contexto da conversa antes de iniciar a validação.

    **Transcrição da ligação:**
    {state['transcricao']}

    Responda apenas com um JSON válido no seguinte formato:
    {{
      "status": "Conforme" ou "Erro Grave",
      "justificativa": "Explique objetivamente o ocorrido, se houve o diálogo."
    }}
    """
    resposta = llm.invoke(prompt)
    try:
        match = re.search(r"\{.*\}", resposta.content, re.DOTALL)
        resultado = json.loads(match.group()) if match else {
            "status": "Erro Grave",
            "justificativa": resposta.content.strip()
        }
    except:
        resultado = {
            "status": "Erro Grave",
            "justificativa": resposta.content.strip()
        }
    logging.info(f"📋 Resultado do contexto da ligação: {resultado}")
    resultado["peso"] = 0
    resultado["pontuacao"] = 0
    state["resultado"]["contexto_ligacao"] = resultado
    return state

def gravar_resultados_node(state: FullState) -> FullState:
    import psycopg2
    from datetime import datetime
    logging.info("📥 Iniciando gravação de resultados...")
    resultado_dict = state.get("resultado", {})
    if not isinstance(resultado_dict, dict):
        logging.warning("⚠️ 'resultado' não é um dicionário. Nada será gravado.")
        return state
    try:
        ligacao_id = state.get("dados_redshift", {}).get("ligacao_id", "")
        conn = psycopg2.connect(
            dbname = REDSHIFT_DB,
            user = REDSHIFT_USER,
            password = REDSHIFT_PASSWORD,
            host= REDSHIFT_HOST,
            port="5439"  # Porta padrão do Redshift
        )
        cursor = conn.cursor()
        create_sql = """
        CREATE TABLE IF NOT EXISTS ods.ods_analise_qualidade_telefonia (
            ligacao_id VARCHAR(100),
            item VARCHAR(100),
            status VARCHAR(50),
            justificativa VARCHAR(2000),
            pontuacao INT,
            conversa_valida INT DEFAULT 1,
            data_hora_execucao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """
        cursor.execute(create_sql)
        conversa_valida = 1 if state["resultado"].get("contexto_ligacao", {}).get("status") == "Conforme" else 0
        rows = [
            (
                ligacao_id,
                item,
                resultado.get("status", ""),
                resultado.get("justificativa", ""),
                resultado.get("pontuacao", 0),
                conversa_valida,
                datetime.utcnow()
            )
            for item, resultado in resultado_dict.items()
        ]
        if rows:
            cursor.executemany(
                """
                INSERT INTO ods.ods_analise_qualidade_telefonia
                (ligacao_id, item, status, justificativa, pontuacao, conversa_valida, data_hora_execucao)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                rows
            )
            conn.commit()
            logging.info(f"✅ Resultados gravados no Redshift para ligação {ligacao_id}")
        else:
            logging.warning(f"⚠️ Nenhum resultado encontrado para gravar para ligação {ligacao_id}")
        cursor.close()
        conn.close()
    except Exception as e:
        logging.error(f"❌ Erro ao gravar resultados no Redshift para ligação {ligacao_id}: {e}")
    return state