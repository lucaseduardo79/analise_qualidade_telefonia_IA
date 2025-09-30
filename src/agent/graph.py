from langgraph.graph import StateGraph, END
from .state import FullState, obter_formulario_e_pontuacao
from .nodes import (
    ler_transcricao_node,
    inferir_speakers_node,
    processar_transcricao_node,
    preparar_campos_sistemicos_node,
    avaliar_registros_sistemicos_node,
    avaliar_contexto_ligacao_node,
    gravar_resultados_node,
    gerar_avaliador
)

def criar_full_graph(formulario_items, pontuacoes):
    full_graph = StateGraph(FullState)

    # Nós fixos
    full_graph.add_node("ler_transcricao", ler_transcricao_node)
    full_graph.add_node("inferir_speakers", inferir_speakers_node)
    full_graph.add_node("processar_transcricao", processar_transcricao_node)
    full_graph.add_node("preparar_campos_sistemicos", preparar_campos_sistemicos_node)
    full_graph.add_node("avaliar_registros_sistemicos", avaliar_registros_sistemicos_node)
    full_graph.add_node("avaliar_contexto_ligacao", avaliar_contexto_ligacao_node)
    full_graph.add_node("gravar_resultados", gravar_resultados_node)

    avaliadores = []

    def gerar_func_avaliador_dinamico(campo_id, descricao, peso):
        def func(state: FullState) -> FullState:
            state["item_atual"] = campo_id
            return gerar_avaliador(
                campo_id,
                descricao,
                peso=peso,
                ligacao_id=state["dados_redshift"].get("ligacao_id", ""),
                ligacao_observacao=state["dados_redshift"].get("ligacao_observacao", ""),
                ligacao_subtabulacao=state["dados_redshift"].get("ligacao_subtabulacao", ""),
                tabulacao_descricao=state["dados_redshift"].get("tabulacao_descricao", ""),
                tipo_usuario=state["dados_redshift"].get("dw_tipo_usuario", ""),
                neotel_tipo_discador=state["dados_redshift"].get("neotel_tipo_discador", "")
            )(state)
        return func

    for campo_id, descricao in formulario_items:
        peso = pontuacoes.get(campo_id, 0)
        node_name = f"avaliar_{campo_id}"
        full_graph.add_node(node_name, gerar_func_avaliador_dinamico(campo_id, descricao, peso))
        avaliadores.append(node_name)

    if not avaliadores:
        raise ValueError("Nenhum avaliador foi adicionado ao grafo. Verifique `formulario_items`.")

    # Conexões do grafo
    full_graph.set_entry_point("ler_transcricao")
    full_graph.add_edge("ler_transcricao", "inferir_speakers")
    full_graph.add_edge("inferir_speakers", "processar_transcricao")
    full_graph.add_edge("processar_transcricao", "preparar_campos_sistemicos")
    full_graph.add_edge("preparar_campos_sistemicos", "avaliar_contexto_ligacao")
    full_graph.add_conditional_edges(
        "avaliar_contexto_ligacao",
        lambda state: avaliadores[0] if state["resultado"].get("contexto_ligacao", {}).get("status") == "Conforme" else "gravar_resultados"
    )
    for i in range(len(avaliadores) - 1):
        full_graph.add_edge(avaliadores[i], avaliadores[i + 1])
    full_graph.add_edge(avaliadores[-1], "avaliar_registros_sistemicos")
    full_graph.add_edge("avaliar_registros_sistemicos", "gravar_resultados")
    full_graph.add_edge("gravar_resultados", END)

    return full_graph.compile()