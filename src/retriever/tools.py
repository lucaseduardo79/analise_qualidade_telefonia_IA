import boto3
import pandas as pd
import logging
import json
from botocore.exceptions import ClientError
from utils.config import bucket, AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY, REDSHIFT_DB, REDSHIFT_USER, REDSHIFT_PASSWORD, REDSHIFT_HOST, AWS_DEFAULT_REGION
import psycopg2

def query_redshift(query: str) -> pd.DataFrame:
    try:
        conn = psycopg2.connect(
            dbname=REDSHIFT_DB,
            user=REDSHIFT_USER,
            password=REDSHIFT_PASSWORD,
            host= REDSHIFT_HOST,
            port="5439"
        )
        df = pd.read_sql(query, conn)
        conn.close()
        return df
    except Exception as e:
        logging.error(f"[ERROR] Erro ao executar query no Redshift: {e}")
        return pd.DataFrame()

def load_call_history():
    sql_query_with_filter = """
    SELECT
        h.call_id,
        h.recording_id,
        h.call_notes,
        h.call_category,
        h.call_description,
        h.user_type,
        h.call_direction
    FROM
        staging.call_history h
    WHERE
        h.call_direction IN ('Outbound', 'Inbound')
        AND h.user_type = 'CUSTOMER'
        AND h.recording_id IS NOT NULL
        AND LENGTH(TRIM(h.recording_id)) > 0
        AND NOT EXISTS (
            SELECT 1
            FROM analytics.call_quality_analysis a
            WHERE a.call_id = h.call_id
        )
    """
    sql_query_sem_not_exists = """
    SELECT
        st.ligacao_id,
        st.ligacao_gravacao_id,
        st.ligacao_observacao,
        st.ligacao_subtabulacao,
        st.tabulacao_descricao,
        st.dw_tipo_usuario,
        st.neotel_tipo_discador
    FROM
        stg.stg_ods_historico_ligacao st
    WHERE
        st.neotel_tipo_discador IN ('Ativo', 'Receptivo')
        AND st.dw_tipo_usuario = 'PROSPECT'
        AND st.ligacao_gravacao_id IS NOT NULL
        AND LENGTH(TRIM(st.ligacao_gravacao_id)) > 0
    """
    try:
        df = query_redshift(sql_query_com_not_exists)
    except Exception as e:
        logging.warning(f"[WARN] Erro ao executar query com NOT EXISTS: {e}")
        logging.info("[INFO] Tentando sem NOT EXISTS...")
        df = query_redshift(sql_query_sem_not_exists)
    if df.empty:
        logging.info("[INFO] Nenhuma ligação encontrada.")
    else:
        logging.info(f"[INFO] {len(df)} ligações carregadas do Redshift.")
        df["pasta"] = df.apply(
            lambda row: f"rui_barbort_audio_analysis/prospect/{'ativo' if row['neotel_tipo_discador'] == 'Ativo' else 'receptivo'}/transcripts",
            axis=1
        )
        df["nome_arquivo"] = df["ligacao_gravacao_id"].apply(lambda x: f"audio_transcript_{x}.txt")
    return df

def ler_json_txt_do_s3(bucket: str, pasta: str, nome_arquivo: str) -> dict:
    s3 = boto3.client(
        "s3",
        aws_access_key_id=AWS_ACCESS_KEY_ID,
        aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
        region_name=AWS_DEFAULT_REGION
    )
    chave = f"{pasta}/{nome_arquivo}"
    logging.info(f"[INFO] Lendo transcrição do S3... Bucket: {bucket} | Chave: {chave}")
    try:
        response = s3.get_object(Bucket=bucket, Key=chave)
        conteudo = response['Body'].read().decode('utf-8')
        return json.loads(conteudo)
    except ClientError as e:
        if e.response['Error']['Code'] == 'NoSuchKey':
            raise FileNotFoundError(f"[ERROR] Arquivo não encontrado no S3: {chave}")
        raise RuntimeError(f"[ERROR] Erro ao acessar o S3: {e}")

def processar_transcricao_json(transcricao_json):
    if isinstance(transcricao_json, str):
        return transcricao_json
    if isinstance(transcricao_json, dict):
        texto_principal = transcricao_json.get("text") or transcricao_json.get("Text")
        if texto_principal:
            segments = transcricao_json.get("segments") or transcricao_json.get("Segments", [])
            if segments:
                segmentos = []
                for segment in segments:
                    tempo_inicio = segment.get("start") or segment.get("Start", 0)
                    tempo_fim = segment.get("end") or segment.get("End", 0)
                    texto_segmento = segment.get("text") or segment.get("Text", "")
                    speaker = segment.get("speaker") or segment.get("Speaker", "Desconhecido")
                    if tempo_inicio is None:
                        tempo_inicio = 0
                    if tempo_fim is None:
                        tempo_fim = 0
                    if texto_segmento is None:
                        texto_segmento = ""
                    if speaker is None:
                        speaker = "Desconhecido"
                    speaker_lower = speaker.lower()
                    if "atendente" in speaker_lower or "agent" in speaker_lower or "operador" in speaker_lower:
                        speaker_padronizado = "Atendente"
                    elif "cliente" in speaker_lower or "customer" in speaker_lower or "lead" in speaker_lower:
                        speaker_padronizado = "Cliente"
                    else:
                        speaker_padronizado = speaker
                    texto_segmento = str(texto_segmento).strip()
                    if texto_segmento:
                        segmentos.append(f"[{tempo_inicio:.1f}s-{tempo_fim:.1f}s] {speaker_padronizado}: {texto_segmento}")
                return f"TRANSCRIÇÃO COMPLETA:\n{texto_principal}\n\nDETALHES POR SEGMENTO:\n" + "\n".join(segmentos)
            return texto_principal
        else:
            segments = transcricao_json.get("segments") or transcricao_json.get("Segments", [])
            if segments:
                textos = []
                for segment in segments:
                    texto_seg = segment.get("text") or segment.get("Text", "")
                    speaker = segment.get("speaker") or segment.get("Speaker", "Desconhecido")
                    if texto_seg is not None:
                        textos.append(f"{speaker}: {str(texto_seg).strip()}")
                return " ".join(textos)
    return str(transcricao_json)