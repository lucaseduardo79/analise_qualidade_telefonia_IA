import pandas as pd
import logging
from agent.graph import criar_full_graph
from agent.states import FullState, obter_formulario_e_pontuacao
from retriever.tools import carregar_historico_ligacoes, ler_json_txt_do_s3, processar_transcricao_json
from utils.config import bucket

def run(lote_ligacoes=None):
    logging.info("🚀 Iniciando execução do aplicativo...")
    if lote_ligacoes is not None:
        df_ligacoes = pd.DataFrame(lote_ligacoes)
    else:
        df_ligacoes = carregar_historico_ligacoes()
    if df_ligacoes.empty:
        logging.warning("⚠️ Nenhuma ligação encontrada para avaliação.")
        return
    for _, linha in df_ligacoes.iterrows():
        dados = linha.to_dict()
        tipo_discador = dados.get("neotel_tipo_discador", "").upper()
        formulario_items, pontuacoes = obter_formulario_e_pontuacao(tipo_discador)
        logging.info(f"🧾 Tipo de discador: {tipo_discador} | Itens do formulário: {len(formulario_items)}")
        full_app = criar_full_graph(formulario_items, pontuacoes)
        arquivo = f"audio_transcript_{dados['ligacao_gravacao_id']}.txt"
        dados["nome_arquivo"] = arquivo
        logging.info(f"📞 Avaliando ligação: {dados.get('ligacao_id')} | Arquivo: {arquivo}")
        dir_tipo_discador = "ativo" if tipo_discador == "ATIVO" else "receptivo"
        pasta = f"rui_barbort_audio_analysis/prospect/{dir_tipo_discador}/transcripts"
        try:
            logging.info("📥 Lendo transcrição do S3...")
            transcricao_json = ler_json_txt_do_s3(bucket, pasta, arquivo)
            logging.info("🧾 Processando transcrição...")
            transcricao_processada = processar_transcricao_json(transcricao_json)
            logging.info("🤖 Executando avaliação com LangGraph...")
            entrada = {
                "transcricao": transcricao_processada,
                "transcricao_json": transcricao_json,
                "resultado": {},
                "dados_redshift": dados,
                "tentativas_registros": 0
            }
            resultado = full_app.invoke(entrada, config={"recursion_limit": 50})
            logging.info("✅ Avaliação finalizada com sucesso")
        except FileNotFoundError as e:
            logging.warning(f"⚠️ Ligação pulada – {str(e)}")
            continue
        except Exception as e:
            logging.error(f"❌ Erro ao avaliar ligação {dados.get('ligacao_id')}: {e}")
            continue
    logging.info("🏁 Lote processado com sucesso.")

if __name__ == "__main__":
    run()