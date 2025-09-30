from typing import TypedDict, Dict, Union, Annotated

# Definição do estado
class FullState(TypedDict):
    dados_redshift: Annotated[dict, "union"]
    transcricao_json: dict
    transcricao: Annotated[str, "union"]
    resultado: dict
    campos_sistemicos: dict
    tentativas_registros: int

# Formulários e pontuações
OUTBOUND_FORM = [
    ("abertura", "O agente tem até 4 segundos para iniciar o atendimento após a conexão da chamada."),
    ("etica", "Conduzir o atendimento de forma profissional, respeitosa e imparcial, seguindo normas de conduta e tratando o cliente com dignidade. Envolve ser transparente, honesto e manter um comportamento adequado, garantindo que todas as interações sejam baseadas em princípios de respeito, confidencialidade e integridade."),
    ("informacao", "Fornecer dados imprecisos, errados ou insuficientes, que não atendem às necessidades ou expectativas do cliente, comprometendo a clareza e a confiabilidade da comunicação. Isso pode gerar confusão ou frustração, afetando a qualidade do atendimento."),
    ("engajamento", "Atendimentos em que não é identificada nenhuma tentativa de argumentação nos casos em que o cliente recusa a proposta de serviço."),
    ("privacidade", "O agente deve informar ao cliente sobre o link da política de privacidade, sempre que o lead for direcionado ao setor comercial."),
    ("simpatia", "Refere-se à capacidade do agente de iniciar o atendimento de forma clara, profissional e com uma postura positiva. Isso envolve uma saudação calorosa e a apresentação de si mesmo de maneira confiável, demonstrando entusiasmo e empatia. A energia positiva e a simpatia ajudam a criar uma conexão imediata com o cliente, tornando a interação mais agradável e promovendo um ambiente de comunicação eficaz e acolhedor."),
    ("personalizacao", "Chamar o cliente pelo nome gera proximidade/conexão, Após a identificação, durante o atendimento devemos chamar o cliente pelo nome ao menos mais uma vez, também devemos estar atentos a forma como o cliente nos pede tratamento, ou seja, se ele se apresentar como 'doutor', 'senhor', 'dona'. Vamos chama-lo/trata-lo da maneira com a qual ele se apresentou."),
    ("objetivo", "O agente comunica imediatamente e de maneira concisa o motivo da ligação ou interação, evitando ambiguidades. Isso ajuda o cliente a entender rapidamente o objetivo do atendimento, criando um ambiente de comunicação eficiente e transparente."),
    ("identificacao", "O agente realiza a identificação do titular ou responsável de maneira clara eeficiente logo no início doatendimento, garantindoque os dados sejam confirmados de forma precisa. Ele solicita as informaçõesnecessárias de maneira cortês e profissional, sempre respeitando as normas desegurança e privacidade. O agente também verifica se a pessoa com quem estáfalando é o titular da conta ou responsável autorizado."),
    ("perguntas", "O agente deve fazer perguntas estratégicas para identificar e compreender as necessidades e expectativas do cliente, garantindo uma solução mais eficaz e personalizada."),
    ("escuta", "O agente deve demonstrar habilidade em entender e escutar ativamente a solicitação do cliente, prestando total atenção ao que está sendo exposto. Captando tanto os detalhes explícitos quanto as necessidades implícitas. Durante a conversa, deve-se evitar interrupções desnecessárias, permitindo que o cliente se expresse completamente. As respostas precisam ser transmitidas de maneira focada e pertinente, refletindo o entendimento da situação."),
    ("contato_secundario", "Sempre que um Lead for direcionado ao setor Comercial, é obrigatória a tentativa de confirmação de um segundo telefone e e-mail. Isso significa que o atendente deve perguntar explicitamente se o cliente possui outro número ou outro e-mail de contato, mesmo que o cliente opte por não fornecer. Caso o cliente informe novos dados, esses devem ser registrados no sistema. Se o cliente estiver apressado e indicar que não pode continuar a ligação, essa exceção pode ser considerada. O atendimento será considerado CONFORME se houver evidência clara de que o atendente perguntou sobre outros meios de contato, mesmo que o cliente não os forneça."),
    ("urgencia", "Ter senso de urgência envolve agir com agilidade e foco, garantindo que o cliente sinta que sua demanda é importante e que está sendo tratada com a devida prioridade."),
    ("contorno_objecao", "Contornar objeções deforma assertiva é a habilidade de responder às dúvidas ou resistências do cliente de maneira clara, confiante e respeitosa, sem ser agressivo ou evasivo."),
    ("ausencia", "Se o agente se ausentar, é necessário informar ao cliente previamente e agradecer por ter aguardado após a retomada do atendimento"),
    ("empatia", "Demonstra compreensão e interesse nas necessidades do cliente."),
    ("linguagem", "Refere-se ao uso repetitivo de expressões desnecessárias, como 'tipo', 'né', 'então' ou outros termos que não agregam valor à comunicação, comprometendo a clareza e a objetividade do discurso. Além disso, envolve o uso incorreto do gerúndio, quando este é empregado de forma excessiva ou inadequada, como em frases que indicam ações simultâneas ou indefinidas de maneira imprecisa, por exemplo: 'estou fazendo a verificação para resolver isso' em vez de 'vou verificar isso'. Isso pode prejudicar a comunicação e causar uma impressão de falta de profissionalismo e clareza."),
    ("postura", "Comportamento do agente de manter uma atitude cordial, entusiástica e envolvente durante a interação, criando uma experiência positiva e dinâmica para o cliente."),
    ("clareza", "Linguagem acessível, sem jargões."),
    ("fechamento", "A finalização do atendimento é também um momento em que podemos fidelizar nosso cliente, portanto é importante fechar com chave de ouro. Finalize com simpatia e cordialidade, ao cliente que não deseja negociar no momento lembre-se de indicar nossos canais de atendimento e comunicação para um novocontato no futuro. E claro, o cliente que irá seguir para o comercial viaWhatsApp, precisa ser orientado que precisa responder nossa primeira mensagempara que seja possível darmos continuidade.")
]

OUTBOUND_SCORING = {
    "abertura": 2,
    "etica": 0,
    "informacao": 0,
    "engajamento": 0,
    "privacidade": 0,
    "simpatia": 7,
    "personalizacao": 5,
    "objetivo": 7,
    "identificacao": 5,
    "perguntas": 5,
    "escuta": 8,
    "contato_secundario": 5,
    "urgencia": 5,
    "contorno_objecao": 8,
    "ausencia": 4,
    "empatia": 5,
    "linguagem": 5,
    "postura": 7,
    "clareza": 7,
    "fechamento": 5
}

INBOUND_FORM = [
    ("abertura", "O agente tem até 4 segundos para iniciar o atendimento após a conexão da chamada."),
    ("etica", "Conduzir o atendimento de forma profissional, respeitosa e imparcial, seguindo normas de conduta e tratando o cliente com dignidade. Envolve ser transparente, honesto e manter um comportamento adequado, garantindo que todas as interações sejam baseadas em princípios de respeito, confidencialidade e integridade."),
    ("informacao", "Fornecer dados imprecisos, errados ou insuficientes, que não atendem às necessidades ou expectativas do cliente, comprometendo a clareza e a confiabilidade da comunicação. Isso pode gerar confusão ou frustração, afetando a qualidade do atendimento."),
    ("engajamento", "Atendimentos em que não é identificada nenhuma tentativa de argumentação nos casos em que o cliente recusa a proposta de serviço."),
    ("privacidade", "O agente deve informar ao cliente sobre o link da política de privacidade, sempre que o lead for direcionado ao setor comercial."),
    ("simpatia", "Refere-se à capacidade do agente de iniciar o atendimento de forma clara, profissional e com uma postura positiva. Isso envolve uma saudação calorosa e a apresentação de si mesmo de maneira confiável, demonstrando entusiasmo e empatia. A energia positiva e a simpatia ajudam a criar uma conexão imediata com o cliente, tornando a interação mais agradável e promovendo um ambiente de comunicação eficaz e acolhedor."),
    ("personalizacao", "Chamar o cliente pelo nome gera proximidade/conexão, Após a identificação, durante o atendimento devemos chamar o cliente pelo nome ao menos mais uma vez, também devemos estar atentos a forma como o cliente nos pede tratamento, ou seja, se ele se apresentar como 'doutor', 'senhor', 'dona'. Vamos chama-lo/trata-lo da maneira com a qual ele se apresentou."),
    ("identificacao", "O agente realiza a identificação do titular ou responsável de maneira clara eeficiente logo no início doatendimento, garantindoque os dados sejam confirmados de forma precisa. Ele solicita as informaçõesnecessárias de maneira cortês e profissional, sempre respeitando as normas desegurança e privacidade. O agente também verifica se a pessoa com quem estáfalando é o titular da conta ou responsável autorizado."),
    ("escuta", "O agente deve demonstrar habilidade em entender e escutar ativamente a solicitação do cliente, prestando total atenção ao que está sendo exposto. Captando tanto os detalhes explícitos quanto as necessidades implícitas. Durante a conversa, deve-se evitar interrupções desnecessárias, permitindo que o cliente se expresse completamente. As respostas precisam ser transmitidas de maneira focada e pertinente, refletindo o entendimento da situação."),
    ("contato_secundario", "Sempre que um Lead for direcionado ao setor Comercial, é obrigatória a tentativa de confirmação de um segundo telefone e e-mail. Isso significa que o atendente deve perguntar explicitamente se o cliente possui outro número ou outro e-mail de contato, mesmo que o cliente opte por não fornecer. Caso o cliente informe novos dados, esses devem ser registrados no sistema. Se o cliente estiver apressado e indicar que não pode continuar a ligação, essa exceção pode ser considerada. O atendimento será considerado CONFORME se houver evidência clara de que o atendente perguntou sobre outros meios de contato, mesmo que o cliente não os forneça."),
    ("urgencia", "Ter senso de urgência envolve agir com agilidade e foco, garantindo que o cliente sinta que sua demanda é importante e que está sendo tratada com a devida prioridade."),
    ("contorno_objecao", "Contornar objeções deforma assertiva é a habilidade de responder às dúvidas ou resistências do cliente de maneira clara, confiante e respeitosa, sem ser agressivo ou evasivo."),
    ("ausencia", "Se o agente se ausentar, é necessário informar ao cliente previamente e agradecer por ter aguardado após a retomada do atendimento"),
    ("empatia", "Demonstra compreensão e interesse nas necessidades do cliente. Quando o cliente compartilha informações relevantes, explica o motivo do contato ou expressa insatisfação, é essencial mostrar que compreendemos sua situação e que reconhecemos quando a experiência dele não atendeu às expectativas. Isso transmite o cuidado e o compromisso em resolver a questão de forma satisfatória."),
    ("linguagem", "Refere-se ao uso repetitivo de expressões desnecessárias, como 'tipo', 'né', 'então' ou outros termos que não agregam valor à comunicação, comprometendo a clareza e a objetividade do discurso. Além disso, envolve o uso incorreto do gerúndio, quando este é empregado de forma excessiva ou inadequada, como em frases que indicam ações simultâneas ou indefinidas de maneira imprecisa, por exemplo: 'estou fazendo a verificação para resolver isso' em vez de 'vou verificar isso'. Isso pode prejudicar a comunicação e causar uma impressão de falta de profissionalismo e clareza."),
    ("postura", "Comportamento do agente de manter uma atitude cordial, entusiástica e envolvente durante a interação, criando uma experiência positiva e dinâmica para o cliente."),
    ("tom_de_voz","O agente deve se comunicar com tom de voz adequado. Tom amigável, profissional, empático."),
    ("pausa","É importante aguardar as pausas naturais na fala do cliente para inserir sua argumentação ou resposta. Interromper ou falar simultaneamente com o cliente pode prejudicar a comunicação e afetar a qualidade do atendimento."),
    ("clareza", "Linguagem acessível, sem jargões."),
    ("fechamento", "A finalização do atendimento é também um momento em que podemos fidelizar nosso cliente, portanto é importante fechar com chave de ouro. Finalize com simpatia e cordialidade, ao cliente que não deseja negociar no momento lembre-se de indicar nossos canais de atendimento e comunicação para um novocontato no futuro. E claro, o cliente que irá seguir para o comercial viaWhatsApp, precisa ser orientado que precisa responder nossa primeira mensagempara que seja possível darmos continuidade.")
]

INBOUND_SCORING = {
    "abertura": 2,
    "etica": 0,
    "informacao": 0,
    "engajamento": 0,
    "privacidade": 0,
    "simpatia": 7,
    "personalizacao": 7,
    "identificacao": 5,
    "escuta": 7,
    "contato_secundario": 5,
    "urgencia": 10,
    "contorno_objecao": 7,
    "ausencia": 2,
    "empatia": 5,
    "linguagem": 2,
    "postura": 7,
    "tom_voz": 8,
    "pausa": 7,
    "clareza": 4,
    "fechamento": 5
}

def obter_formulario_e_pontuacao(tipo_chamada: str):
    if tipo_chamada.upper() == "RECEPTIVO":
        return INBOUND_FORM, INBOUND_SCORING
    return OUTBOUND_FORM, OUTBOUND_SCORING