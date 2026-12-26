import random

TEMPO_HEMATOLOGIA = 3.0      # minutos (enunciado 8.4)
TEMPO_BIOQUIMICA = 10.0      # minutos (enunciado 8.4)
PROP_HEMATOLOGIA = 0.5       # cada ampostra tem 50% de prob de ser de hematologia (suposição)
INTERVALO_CALIBRACAO = 240.0 # calibra de 4 em 4 horas (suposição), por ser meio turno
DURACAO_CALIBRACAO = 15.0
PROB_AVARIA = 0.02           # 2% de avaria depois de cada análise (suposição)
DURACAO_AVARIA = 30.0

# Cria o parque de máquinas. Com especialização, metade é HEM e o resto BIO
def cria_maquinas(config):
    maquinas = []
    for i in range(config["num_maquinas"]):
        tipo = "GERAL"
        if config.get("especializacao", False):
            if i < config["num_maquinas"] // 2:             #esta a dizer que metade é de hem e outra metade de bioquimica
                tipo = "HEM"
            else:
                tipo = "BIO"
        maquinas.append({
            "id": f"MQ_{i+1}",
            "tipo": tipo,
            "estado": "LIVRE",
            "ocupada": False,
            "amostra_atual": None,
            "inicio_ocupacao": 0.0,
            "tempo_total_trabalho": 0.0,
            "total_processadas": 0,
            "proxima_calibracao": INTERVALO_CALIBRACAO
        })
    return maquinas


# Escolhe o tipo de análise de uma amostra que chega               Porque existe: se há máquinas especializadas, cada amostra precisa de um tipo para se saber para que máquina e para que fila vai.
def sorteia_tipo(config):
    tipo = "GERAL"
    if config.get("especializacao", False):
        if random.random() < PROP_HEMATOLOGIA:
            tipo = "HEM"
        else:
            tipo = "BIO"
    return tipo


# Duração média da análise, conforme o tipo
def media_servico(config, tipo):
    media = config["mean_service_time"]
    if tipo == "HEM":
        media = TEMPO_HEMATOLOGIA
    elif tipo == "BIO":
        media = TEMPO_BIOQUIMICA
    return media


# Primeira máquina livre e do tipo certo (None se não houver)
def procura_maquina_livre(maquinas, tipo):
    i = 0
    encontrada = False
    while not encontrada and i < len(maquinas):
        if maquinas[i]["tipo"] == tipo and not maquinas[i]["ocupada"]:
            encontrada = True
        else:
            i = i + 1
    resultado = None
    if encontrada:
        resultado = maquinas[i]
    return resultado

# Minutos que a máquina tem de parar depois de uma análise (0 = não para)  O que faz: quando uma máquina acaba uma análise, verifica se tem de parar para calibração ou por avaria.
def tempo_paragem(maq, tempo_atual, config):
    duracao = 0.0                                                                     #Começa por assumir que a máquina não para.
    if config.get("calibracao", False) and tempo_atual >= maq["proxima_calibracao"]: #a calibração estar ligada e já ter chegado a hora marcada. A primeira é ao minuto 240.
        duracao = DURACAO_CALIBRACAO
        maq["proxima_calibracao"] = tempo_atual + INTERVALO_CALIBRACAO
    if config.get("avarias", False) and random.random() < PROB_AVARIA:
        duracao = duracao + DURACAO_AVARIA
    return duracao

