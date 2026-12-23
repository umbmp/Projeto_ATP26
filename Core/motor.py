import filas
import geradores_random as gr

# Tipos de evento
EVENTO_CHEGADA = "CHEGADA"   
EVENTO_SAIDA = "SAIDA"       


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




# Devolve a primeira máquina livre, ou None se estiverem todos ocupados.
def procuraMaquinaLivre(maquinas):
    i = 0
    encontrada = False
    while not encontrada and i < len(maquinas):
        if not maquinas[i]["ocupada"]: 
            encontrada = True
        else:
            i = i + 1

    return maquinas[i] if encontrada else None


# SIMULAÇÃO

def simula_laboratorio(config):
    # Timer da simulação
    tempo_atual = 0.0
    contador_amostras = 0

    maquinas = [
        {
            "id": f"MQ_{i+1}",
            "ocupada": False,
            "amostra_atual": None,
            "inicio_ocupacao": 0.0,
            "tempo_total_trabalho": 0.0,
            "total_processadas": 0
        }
        for i in range(config["num_maquinas"])
    ]
    
    # Duas filas: o que vai acontecer (eventos) e quem está à espera (amostras)
    lista_eventos = filas.criaQueue()   
    fila_espera = filas.criaQueue()     

    
    # Antes de começar, gera todas as chegadas do turno
    t_chegada = 0.0
    while t_chegada < config["simulation_time"]:
        # Sorteia o intervalo e avança até à hora dessa chegada
        delta_t = gr.gera_intervalo_chegada(config["lambda_rate"])
        t_chegada += delta_t
        
        contador_amostras = contador_amostras + 1
        # Evento = (instante, tipo, id da amostra, informação extra)
        ev_chegada = (
            t_chegada,
            EVENTO_CHEGADA,
            f"A_{contador_amostras:03d}",
            {"tempo_chegada": t_chegada}
        )
        lista_eventos = filas.enqueue_evento(lista_eventos, ev_chegada)

    
    # Resolver um evento de cada vez, por ordem de tempo
    while not filas.isEmpty(lista_eventos):
        # Retirar o próximo evento cronológico da fila com dequeue()
        evento_atual = filas.dequeue(lista_eventos)

        tempo_atual = evento_atual[0]
        tipo_evento = evento_atual[1]
        id_amostra = evento_atual[2]
        info_evento = evento_atual[3] if len(evento_atual) > 3 else {}
        
        # chegou uma amostra
        if tipo_evento == EVENTO_CHEGADA:

            maquina_livre = procuraMaquinaLivre(maquinas)
            
            if maquina_livre:
                maquina_livre["ocupada"] = True
                maquina_livre["amostra_atual"] = id_amostra
                maquina_livre["inicio_ocupacao"] = tempo_atual
                
                # Gerar a duração da verificação da amostra
                duracao = gr.gera_tempo_servico(config["service_distribution"], 
                                           config["mean_service_time"], 
                                           config.get("service_std_dev", 2.0))
                
                # Verificar instante de saída
                ev_saida = (tempo_atual + duracao, EVENTO_SAIDA, id_amostra, {
                    "id_maquina": maquina_livre["id"],
                    "tempo_chegada": tempo_atual,
                    "tempo_inicio": tempo_atual,
                    "tempo_servico": duracao
                })
                lista_eventos = filas.enqueue_evento(lista_eventos, ev_saida)

            # Se as maquinas estiverem todas ocupadas temos que colocar numa fila de espera
            else:
                nova_amostra = {"id": id_amostra, "tempo_chegada": tempo_atual}
                
                if "prioridade" in info_evento:
                    nova_amostra["prioridade"] = info_evento["prioridade"]
                    nova_amostra["t"] = tempo_atual
                    fila_espera = filas.enqueue_prioridade(fila_espera, nova_amostra)
                else:
                    fila_espera = filas.enqueue(fila_espera, nova_amostra)
                
        # Uma análise terminou
        elif tipo_evento == EVENTO_SAIDA:
            # Perceber qual foi a máquina que acabou
            id_maquina = info_evento["id_maquina"]
            maq = next(m for m in maquinas if m["id"] == id_maquina)
            
            # Atualizar estatísticas de trabalho da máquina
            tempo_trabalho = tempo_atual - maq["inicio_ocupacao"]
            maq["tempo_total_trabalho"] += tempo_trabalho
            maq["total_processadas"] += 1
            
            # Verificar se há amostras na fila de espera
            pode_processar = config.get("drain_queue", True) or (tempo_atual <= config["simulation_time"])
            if not filas.isEmpty(fila_espera) and pode_processar:
                
                proxima = filas.dequeue(fila_espera)
                
                maq["amostra_atual"] = proxima["id"]
                maq["inicio_ocupacao"] = tempo_atual
                
                duracao = filas.gera_tempo_servico(config["service_distribution"], 
                                           config["mean_service_time"], 
                                           config.get("service_std_dev", 2.0))
                
                ev_saida_prox = (tempo_atual + duracao, EVENTO_SAIDA, proxima["id"], {
                    "id_maquina": maq["id"],
                    "tempo_chegada": proxima["tempo_chegada"],
                    "tempo_inicio": tempo_atual,
                    "tempo_servico": duracao
                })
                lista_eventos = filas.enqueue_evento(lista_eventos, ev_saida_prox)

            else: #não há eventos na fila
                maq["ocupada"] = False
                maq["amostra_atual"] = None
    
    # tempo da simulação
    tempo_simulado_real = tempo_atual if tempo_atual > 0 else config["simulation_time"]
    
    # Comprimento médio ponderado da fila (Lq = integral(L(t) dt) / T)
    # Tempos de espera e turnaround
    # Taxas de ocupação
    # Ocupação = tempo a trabalhar / tempo disponível x 100
    total_trabalho_global = sum(m["tempo_total_trabalho"] for m in maquinas)
    ocupacao_global = (total_trabalho_global / (config["num_maquinas"] * tempo_simulado_real)) * 100
    for m in maquinas:
        m["taxa_ocupacao_pct"] = (m["tempo_total_trabalho"] / tempo_simulado_real) * 100
    
    # Devolve os resultados (ainda faltam várias métricas)
    return {
        "tempo_final_simulado": round(tempo_simulado_real, 2),
        "taxa_ocupacao_global": round(ocupacao_global, 1),
        "maquinas": maquinas
    }

# Teste
if __name__ == "__main__":
    res = simula_laboratorio(config_padrao)
    print("Ocupação global:", res["taxa_ocupacao_global"], "%")
    for m in res["maquinas"]:
        print(m["id"], "processou", m["total_processadas"], "amostras")