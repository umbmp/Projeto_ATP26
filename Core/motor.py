
from Core import filas                          
from Core import geradores_random as gr        
from Core import eventos                        
from Core import amostras                       
from Core import equipamentos as eq             

# Tipos de evento
EVENTO_CHEGADA = "CHEGADA"
EVENTO_SAIDA = "SAIDA"
EVENTO_DISPONIVEL = "DISPONIVEL"    # fim de calibração ou avaria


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

def inicia_analise(maq, amostra, tempo_atual, config, lista_eventos):
    maq["ocupada"] = True
    maq["estado"] = "A PROCESSAR"
    maq["amostra_atual"] = amostra["id"]
    maq["inicio_ocupacao"] = tempo_atual

    duracao = gr.gerar_tempo_servico(config["service_distribution"],
                                     eq.media_servico(config, amostra["tipo"]),
                                     config.get("service_std_dev", 2.0))

    evento_saida = eventos.criar_evento_saida(tempo_atual, duracao, amostra["id"],
                                              maq["id"], amostra["prioridade"])
    
    evento_saida[3]["tempo_chegada"] = amostra["tempo_chegada"]
    evento_saida[3]["tempo_inicio"] = tempo_atual
    evento_saida[3]["tempo_servico"] = duracao
    evento_saida[3]["tipo"] = amostra["tipo"]

    return filas.enqueue_evento(lista_eventos, evento_saida)


# A máquina ficou disponível: vai buscar a próxima amostra ou fica livre
def atende_fila(maq, fila_espera, tempo_atual, config, lista_eventos):
    pode_processar = config.get("drain_queue", True) or tempo_atual <= config["simulation_time"]
    fila = fila_espera[maq["tipo"]]

    if pode_processar and not filas.isEmpty(fila):
        proxima_amostra = filas.dequeue(fila)
        lista_eventos = inicia_analise(maq, proxima_amostra, tempo_atual, config, lista_eventos)
    else:
        maq["ocupada"] = False
        maq["estado"] = "LIVRE"
        maq["amostra_atual"] = None
    return lista_eventos


# SIMULAÇÃO

def simula_laboratorio(config):
    # Timer da simulação
    tempo_atual = 0.0
    tempo_fim = 0.0                         # última chegada ou saída
    contador_amostras = 0

    maquinas = eq.cria_maquinas(config)     # máquinas com tipo e estado

    # Fila de eventos e uma fila de espera por tipo de análise
    lista_eventos = filas.criaQueue()
    fila_espera = {"GERAL": filas.criaQueue(),          
                   "HEM": filas.criaQueue(),
                   "BIO": filas.criaQueue()}

   # Antes de começar, gera todas as chegadas do turno
    t_chegada = 0.0
    while t_chegada < config["simulation_time"]:
        # Sorteia o intervalo e avança até à hora dessa chegada
        delta_t = gr.gerar_intervalo_chegada(config["lambda_rate"])
        t_chegada = t_chegada + delta_t

        if t_chegada <= config["simulation_time"]:
            contador_amostras = contador_amostras + 1
            # Evento = (instante, tipo, id da amostra, informação extra)
            ev_chegada = (
                t_chegada,
                EVENTO_CHEGADA,
                f"A_{contador_amostras:03d}",
                {
                    "tempo_chegada": t_chegada,
                    "prioridade": gr.gerar_prioridade()
                }
            )
            # [CORRIGIDO] dentro do if, para não repetir a última chegada
            lista_eventos = filas.enqueue_evento(lista_eventos, ev_chegada)

    amostras_concluidas = []          # registo de cada amostra concluída
    historico = []                    # registo detalhado
    fotografias = []                  # estado do laboratório após cada evento
    tempos_espera = []                
    tempos_resposta = []              
    historico_fila = [(0.0, 0)]                             # (instante, nº em espera)
    historico_prioridade = {1: [(0.0, 0)], 2: [(0.0, 0)]}   # histórico por prioridade

    def registar_historico(instante):
        em_espera = sum(filas.size(f) for f in fila_espera.values())     # três filas
        historico_fila.append((instante, em_espera))
        for p in historico_prioridade:
            n = sum(1 for f in fila_espera.values() for a in f if a["prioridade"] == p)
            historico_prioridade[p].append((instante, n))
        estados = [(m["id"], m["tipo"], m["estado"]) for m in maquinas]  
        fotografias.append((instante, em_espera, estados))

    # Resolver um evento de cada vez, por ordem de tempo
    while not filas.isEmpty(lista_eventos):
        # Retirar o próximo evento cronológico da fila com dequeue()
        evento_atual = filas.dequeue(lista_eventos)

        tempo_atual = evento_atual[0]
        tipo_evento = evento_atual[1]
        id_amostra = evento_atual[2]
        info_evento = evento_atual[3]

        # chegou uma amostra
        if tipo_evento == EVENTO_CHEGADA:
            tempo_fim = tempo_atual
            nova_amostra = {"id": id_amostra,
                            "tempo_chegada": tempo_atual,
                            "tipo": eq.sorteia_tipo(config),        
                            "prioridade": info_evento["prioridade"],
                            "t": tempo_atual}

            maquina_livre = eq.procura_maquina_livre(maquinas, nova_amostra["tipo"])   

            if maquina_livre is not None:
                lista_eventos = inicia_analise(maquina_livre, nova_amostra, tempo_atual,
                                               config, lista_eventos)
            else:
                tipo = nova_amostra["tipo"]
                fila_espera[tipo] = filas.enqueue_prioridade(fila_espera[tipo], nova_amostra)
        
        # Uma análise terminou
        elif tipo_evento == EVENTO_SAIDA:
            tempo_fim = tempo_atual
            # Perceber qual foi a máquina que acabou
            id_maquina = info_evento["id_maquina"]
            maq = next(m for m in maquinas if m["id"] == id_maquina)

            # Atualizar estatísticas de trabalho da máquina
            maq["tempo_total_trabalho"] += tempo_atual - maq["inicio_ocupacao"]
            maq["total_processadas"] += 1

            registo = amostras.criar_amostra(
                id_amostra,
                info_evento["tempo_chegada"],
                info_evento["tempo_inicio"],
                tempo_atual,
                id_maquina,
                info_evento["prioridade"])
            registo["tipo"] = info_evento["tipo"]          #
            amostras_concluidas.append(registo)

            espera = info_evento["tempo_inicio"] - info_evento["tempo_chegada"]
            tempos_espera.append(espera)
            tempos_resposta.append(tempo_atual - info_evento["tempo_chegada"])

            historico.append({                             
                "id": id_amostra,
                "tipo": info_evento["tipo"],
                "prioridade": info_evento["prioridade"],
                "maquina": id_maquina,
                "tempo_chegada": info_evento["tempo_chegada"],
                "tempo_inicio": info_evento["tempo_inicio"],
                "tempo_saida": tempo_atual,
                "tempo_espera": espera,
                "tempo_servico": info_evento["tempo_servico"]
            })

            # Possibilidade de uma máquina parar
            paragem = eq.tempo_paragem(maq, tempo_atual, config)
            if paragem > 0:
                maq["estado"] = "PARADA"
                maq["amostra_atual"] = None
                ev_volta = (tempo_atual + paragem, EVENTO_DISPONIVEL, "",
                            {"id_maquina": maq["id"]})
                lista_eventos = filas.enqueue_evento(lista_eventos, ev_volta)
            else:
                lista_eventos = atende_fila(maq, fila_espera, tempo_atual, config, lista_eventos)

        
        elif tipo_evento == EVENTO_DISPONIVEL:
            maq = next(m for m in maquinas if m["id"] == info_evento["id_maquina"])
            lista_eventos = atende_fila(maq, fila_espera, tempo_atual, config, lista_eventos)

        
        registar_historico(tempo_atual)

    # tempo da simulação
    tempo_simulado_real = tempo_fim if tempo_fim > 0 else config["simulation_time"]

    total_recebidas = contador_amostras
    total_concluidas = len(amostras_concluidas)

    if total_concluidas > 0:
        tempo_espera_medio = sum(tempos_espera) / total_concluidas
        tempo_espera_maximo = max(tempos_espera)        # [CORRIGIDO] nome
        sem_espera = 0
        for e in tempos_espera:
            if e == 0:
                sem_espera = sem_espera + 1
        pct_sem_espera = sem_espera / total_concluidas * 100
        tempo_resposta_medio = sum(tempos_resposta) / total_concluidas   
    else:
        tempo_espera_medio = tempo_espera_maximo = 0.0
        pct_sem_espera = tempo_resposta_medio = 0.0

    # Comprimento médio ponderado da fila (Lq = integral(L(t) dt) / T)
    area = 0.0
    for i in range(len(historico_fila)):
        instante, tamanho = historico_fila[i]
        if i + 1 < len(historico_fila):
            fim = historico_fila[i + 1][0]
        else:
            fim = tempo_simulado_real
        # [PT3] uma máquina pode voltar de uma paragem depois do fim do trabalho
        area = area + tamanho * (min(fim, tempo_simulado_real) - min(instante, tempo_simulado_real))
    comprimento_medio_fila = area / tempo_simulado_real
    comprimento_max_fila = max(tamanho for _, tamanho in historico_fila)

    # Taxas de ocupação
    # Ocupação = tempo a trabalhar / tempo disponível x 100
    total_trabalho_global = sum(m["tempo_total_trabalho"] for m in maquinas)
    ocupacao_global = (total_trabalho_global / (len(maquinas) * tempo_simulado_real)) * 100
    for m in maquinas:
        m["taxa_ocupacao_pct"] = (m["tempo_total_trabalho"] / tempo_simulado_real) * 100

    # Devolve os resultados
    return {
        "tempo_final_simulado": round(tempo_simulado_real, 2),
        "taxa_ocupacao_global": round(ocupacao_global, 1),
        "maquinas": maquinas,
        "amostras": amostras_concluidas,        
        "historico": historico,                 
        "fotografias": fotografias,             
        "total_recebidas": total_recebidas,
        "total_concluidas": total_concluidas,
        "tempos_espera": tempos_espera,
        "tempo_espera_medio": tempo_espera_medio,
        "tempo_espera_maximo": tempo_espera_maximo,
        "pct_sem_espera": pct_sem_espera,
        "tempo_resposta_medio": tempo_resposta_medio,
        "historico_fila": historico_fila,
        "historico_prioridade": historico_prioridade,
        "comprimento_medio_fila": comprimento_medio_fila,
        "comprimento_max_fila": comprimento_max_fila
    }

# Teste
if __name__ == "__main__":
    res = simula_laboratorio(config_padrao)
    print("Ocupação global:", res["taxa_ocupacao_global"], "%")
    for m in res["maquinas"]:
        print(m["id"], "processou", m["total_processadas"], "amostras")