import Core.filas as filas             # funções das filas
import Core.geradores_random as gr     # tempos aleatórios
import Core.equipamentos as eq         # o meu ficheiro

# Tipos de evento
EVENTO_CHEGADA = "CHEGADA"   
EVENTO_SAIDA = "SAIDA"  
EVENTO_DISPONIVEL = "DISPONIVEL"   # fim de calibração ou avaria     


# Valores do enunciado
config_padrao = {
    "lambda_rate": 20.0,               # amostras por hora
    "num_maquinas": 4,                 # máq em paralelo
    "service_distribution": "normal",  # "normal", "exponential" ou "uniform"
    "mean_service_time": 8.0,          # minutos por análise
    "service_std_dev": 2.0,            # desvio-padrão (minutos)
    "simulation_time": 480.0,          # turno de 8 horas
    "drain_queue": True                # acabar a fila depois do turno
}


# Põe uma amostra numa máquina e agenda a saída
def inicia_analise(maq, amostra, tempo_atual, config, lista_eventos):
    maq["ocupada"] = True
    maq["estado"] = "A PROCESSAR"
    maq["amostra_atual"] = amostra["id"]
    maq["inicio_ocupacao"] = tempo_atual

    duracao = gr.gera_tempo_servico(config["service_distribution"],
                                    eq.media_servico(config, amostra["tipo"]),
                                    config.get("service_std_dev", 2.0))
    ev_saida = (tempo_atual + duracao, EVENTO_SAIDA, amostra["id"], {
        "id_maquina": maq["id"],
        "tipo": amostra["tipo"],
        "tempo_chegada": amostra["tempo_chegada"],
        "tempo_inicio": tempo_atual,
        "tempo_servico": duracao
    })
    return filas.enqueue_evento(lista_eventos, ev_saida)         #Devolve só a lista de eventos (a agenda), já com o aviso de saída lá dentro.


# A máquina ficou disponível: vai buscar a próxima amostra ou fica livre. 
def atende_fila(maq, fila_espera, tempo_atual, config, lista_eventos):
    pode_processar = config.get("drain_queue", True) or tempo_atual <= config["simulation_time"] #Só dá False se o drain_queue estiver desligado e o turno já tiver acabado.
    fila = fila_espera[maq["tipo"]]

    if pode_processar and not filas.isEmpty(fila):
        proxima = filas.dequeue(fila)               #Tira a primeira amostra da fila e guarda-a em proxima.
        lista_eventos = inicia_analise(maq, proxima, tempo_atual, config, lista_eventos)
    else:
        maq["ocupada"] = False
        maq["estado"] = "LIVRE"
        maq["amostra_atual"] = None
    return lista_eventos


# SIMULAÇÃO - faz um turno inteiro do laboratório: recebe as opções (config), simula as chegadas e as análises, e devolve os resultados.
def simula_laboratorio(config):    #Recebe as opções da simulação.
    tempo_atual = 0.0
    tempo_fim = 0.0
    contador_amostras = 0
    maquinas = eq.cria_maquinas(config)

    lista_eventos = filas.criaQueue()
    # Uma fila por tipo de análise
    fila_espera = {"GERAL": filas.criaQueue(), "HEM": filas.criaQueue(), "BIO": filas.criaQueue()}

    historico = []      # uma entrada por amostra concluída
    fotografias = []    # estado do laboratório depois de cada evento

    # Antes de começar, gera todas as chegadas do turno
    t_chegada = gr.gera_intervalo_chegada(config["lambda_rate"])                        #Sorteia o minuto da primeira chegada.
    while t_chegada <= config["simulation_time"]:                                       #Repete enquanto a chegada for dentro do turno.
        contador_amostras = contador_amostras + 1
        ev_chegada = (t_chegada, EVENTO_CHEGADA, f"A_{contador_amostras:03d}", {})      #Cria o evento: hora, tipo, nome e notas (vazias). O :03d escreve o número com 3 algarismos: A_007.
        lista_eventos = filas.enqueue_evento(lista_eventos, ev_chegada)                 #Põe o evento na agenda e soma o intervalo até à chegada seguinte.
        t_chegada += gr.gera_intervalo_chegada(config["lambda_rate"])                   #tempo que chegou = tempo que chegou (a anterior) + tempo que demora a chegar

    # Resolver um evento de cada vez, por ordem de tempo
    while not filas.isEmpty(lista_eventos):
        evento_atual = filas.dequeue(lista_eventos)
        tempo_atual = evento_atual[0]
        tipo_evento = evento_atual[1]
        id_amostra = evento_atual[2]
        info = evento_atual[3]

        if tipo_evento == EVENTO_CHEGADA:
            tempo_fim = tempo_atual                                                #para atualizar do tempo da ultima coisa que acabou de acontecer
            amostra = {"id": id_amostra, "tempo_chegada": tempo_atual,
                       "tipo": eq.sorteia_tipo(config)}
            maq = eq.procura_maquina_livre(maquinas, amostra["tipo"])

            if maq is not None:
                lista_eventos = inicia_analise(maq, amostra, tempo_atual, config, lista_eventos)
            elif "prioridade" in info:                                     #decidir como é que a amostra vai entrar na fila de espera (já que não havia nenhuma máquina livre)
                amostra["prioridade"] = info["prioridade"]
                amostra["t"] = tempo_atual                                 #Guarda a hora de entrada na fila
                fila_espera[amostra["tipo"]] = filas.enqueue_prioridade(fila_espera[amostra["tipo"]], amostra)       #mete a amostra no lugar certo (número de prioridade mais baixo à frente).
            else:
                fila_espera[amostra["tipo"]] = filas.enqueue(fila_espera[amostra["tipo"]], amostra)                  #A função filas.enqueue(...) devolve a lista inteira atualizada (a fila completa)

        elif tipo_evento == EVENTO_SAIDA:
            tempo_fim = tempo_atual
            i = 0
            while maquinas[i]["id"] != info["id_maquina"]:
                 i = i + 1
            maq = maquinas[i]                                                                                 #encontrar a maquina
            maq["tempo_total_trabalho"] += tempo_atual - maq["inicio_ocupacao"]                               #quando acabou - quando começou  + tempo total q trabalhou
            maq["total_processadas"] += 1

            historico.append({
                "id": id_amostra,
                "tipo": info["tipo"],
                "maquina": maq["id"],
                "tempo_chegada": info["tempo_chegada"],
                "tempo_inicio": info["tempo_inicio"],
                "tempo_saida": tempo_atual,
                "tempo_espera": info["tempo_inicio"] - info["tempo_chegada"],
                "tempo_servico": info["tempo_servico"]
            })

            paragem = eq.tempo_paragem(maq, tempo_atual, config)                                             #A máquina precisa de parar?
            if paragem > 0:
                maq["estado"] = "PARADA"
                maq["amostra_atual"] = None
                ev_volta = (tempo_atual + paragem, EVENTO_DISPONIVEL, "", {"id_maquina": maq["id"]})           #""   indica nenhuma amostra
                lista_eventos = filas.enqueue_evento(lista_eventos, ev_volta)                            #aviso de que a máquina vai voltar a ficar disponível (ev_volta) na posição certa da agenda          
            else:
                lista_eventos = atende_fila(maq, fila_espera, tempo_atual, config, lista_eventos)

        elif tipo_evento == EVENTO_DISPONIVEL:                                                      #Encontra a máquina que voltou e manda-a à fila.
            i = 0
            while maquinas[i]["id"] != info["id_maquina"]:
                i = i + 1
            maq = maquinas[i]
            lista_eventos = atende_fila(maq, fila_espera, tempo_atual, config, lista_eventos)

        em_espera = len(fila_espera["GERAL"]) + len(fila_espera["HEM"]) + len(fila_espera["BIO"])
        estados = [(m["id"], m["tipo"], m["estado"]) for m in maquinas]
        fotografias.append((tempo_atual, em_espera, estados))

    if tempo_fim > 0:
        tempo_simulado_real = tempo_fim                      #tempo da ultima saida
    else:
        tempo_simulado_real = config["simulation_time"]        #se nao chegou amostras colocar o que ta definido, e porque nao pode dividir por 0

    total_trabalho_global = sum(m["tempo_total_trabalho"] for m in maquinas)
    ocupacao_global = (total_trabalho_global / (config["num_maquinas"] * tempo_simulado_real)) * 100         #Divide o que trabalharam pelo que podiam ter trabalhado, e passa a percentagem.
    for m in maquinas:
        m["taxa_ocupacao_pct"] = (m["tempo_total_trabalho"] / tempo_simulado_real) * 100          #Faz o mesmo para cada máquina e guarda na ficha dela.

    return {
        "tempo_final_simulado": round(tempo_simulado_real, 2),
        "taxa_ocupacao_global": round(ocupacao_global, 1),
        "maquinas": maquinas,
        "total_recebidas": contador_amostras,
        "historico": historico,
        "fotografias": fotografias,
        "historico_fila": [(f[0], f[1]) for f in fotografias]
    }
