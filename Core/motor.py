

import math
import random

# Tipos de evento
EVENTO_CHEGADA = "CHEGADA"   # chegou uma amostra
EVENTO_SAIDA = "SAIDA"       # um analisador acabou uma análise


# Valores padrão do enunciado
config_padrao = {
    "lambda_rate": 20.0,               # amostras por hora
    "num_maquinas": 4,                 # analisadores em paralelo
    "service_distribution": "normal",  # "normal", "exponential" ou "uniform"
    "mean_service_time": 8.0,          # minutos por análise
    "service_std_dev": 2.0,            # desvio-padrão (minutos)
    "simulation_time": 480.0,          # turno de 8 horas
    "drain_queue": True                # acabar a fila depois do turno
}


# ---------- Filas ----------


# A função criaQueue cria uma fila vazia (uma lista).
def criaQueue():
    return []


# A função enqueue coloca um elemento no fim da fila e devolve a fila.
def enqueue(queue, elem):
    # Junta o elemento ao FIM da lista
    queue.append(elem)
    # Devolve a fila atualizada
    return queue


# A função dequeue retira e devolve o primeiro elemento da fila (dá erro se estiver vazia).
def dequeue(queue):
    # Não se pode tirar nada de uma fila vazia: lança um erro
    if isEmpty(queue):
        raise IndexError("Erro: tentativa de efetuar dequeue() numa fila vazia!")
    else:
        # O método pop retira um elemento da lista, devolve-o e deixa a lista alterada
        # Remove e devolve o PRIMEIRO (FIFO: primeiro a entrar, primeiro a sair)
        return queue.pop(0)


# A função front devolve o primeiro elemento sem o retirar.
def front(queue):
    if isEmpty(queue):
        raise IndexError("Erro: tentativa de consultar front() de uma fila vazia!")
    else:
        # Devolve o primeiro, mas ele continua na fila
        return queue[0]


# A função isEmpty diz se a fila está vazia (True ou False).
def isEmpty(queue):
    # True se não tiver elementos
    return len(queue) == 0


# A função size devolve quantos elementos estão na fila.
def size(queue):
    return len(queue)


# A função enqueue_prioridade insere a amostra na fila pela prioridade (1 = urgente, 2 = rotina)
# e, com a mesma prioridade, por ordem de chegada.
def enqueue_prioridade(fila, amostra):
    # Chave = (prioridade, hora de chegada). Menor = passa à frente
    i = 0
    chave_novo = (amostra["prioridade"], amostra["t"])
    
    # Avança por todos os que têm direito a ser atendidos antes
    while i < len(fila) and (fila[i]["prioridade"], fila[i]["t"]) <= chave_novo:
        i += 1
        
    # Insere nesse sítio e devolve uma lista nova
    return fila[:i] + [amostra] + fila[i:]


# ---------- Geradores aleatórios ----------


# A função gera_intervalo_chegada sorteia quantos minutos passam até chegar a próxima amostra.
def gera_intervalo_chegada(taxa_chegada_hora):
    # Converte amostras/HORA em amostras/MINUTO (o motor trabalha em minutos)
    taxa_minuto = taxa_chegada_hora / 60.0
    # Número aleatório entre 0 e 1
    u = random.random()
    # Transforma esse número num intervalo exponencial: minutos até à próxima chegada
    return -math.log(1.0 - u) / taxa_minuto


# A função gera_tempo_servico sorteia quantos minutos demora uma análise, com a distribuição
# escolhida, nunca abaixo de t_minimo.
def gera_tempo_servico(tipo_distrib, media, desvio=2.0, t_minimo=1.0):
    # Escolhe a distribuição pedida na configuração
    if tipo_distrib == "exponential":
        # random.expovariate recebe o parâmetro lambda (taxa = 1.0 / media)
        # Exponencial: muitas análises curtas e algumas muito longas
        return max(t_minimo, random.expovariate(1.0 / media))
        
    elif tipo_distrib == "uniform":
        # Intervalo uniforme centrado na média [media - 3, media + 3]
        # Uniforme: limite inferior (nunca abaixo do mínimo)
        a = max(t_minimo, media - 3.0)
        # Limite superior
        b = media + 3.0
        # Qualquer valor entre a e b é igualmente provável
        return random.uniform(a, b)
        
    elif tipo_distrib == "normal":
        # random.gauss(mu, sigma) com truncatura para valores >= t_minimo
        # Normal: valores à volta da média; max() impede tempos negativos ou nulos
        return max(t_minimo, random.gauss(media, desvio))
        
    # Valor de contingência caso venha outro tipo de distribuição
    return max(t_minimo, media)


# ---------- Simulação ----------


# A função enqueue_evento insere um evento na lista de eventos, mantendo a ordem do tempo.
def enqueue_evento(queue, evento):
    # Começa no início da lista de eventos futuros
    i = 0
    # Avança enquanto os eventos acontecem antes (ou ao mesmo tempo) que o novo
    # evento[0] é o instante do evento
    while i < len(queue) and queue[i][0] <= evento[0]:
        i += 1
    # Nova lista: os anteriores + o novo + os posteriores.
    # Atenção: devolve uma lista NOVA, por isso faz sempre lista = enqueue_evento(lista, ev)
    return queue[:i] + [evento] + queue[i:]


# A função procuraMaquinaLivre devolve o primeiro analisador livre, ou None se estiverem todos ocupados.
def procuraMaquinaLivre(maquinas):
    # i = posição atual; encontrada = já achei uma livre?
    i = 0
    encontrada = False
    # Percorre as máquinas até achar uma livre ou chegar ao fim
    while not encontrada and i < len(maquinas):
        # Se não está ocupada, para; senão passa à seguinte
        if not maquinas[i]["ocupada"]: 
            encontrada = True
        else:
            i += 1
    # CORRIGIDO: o original tinha maquinas[i-1], que devolvia a máquina errada
    return maquinas[i] if encontrada else None


# A função simula_laboratorio corre a simulação completa (chegadas, fila, análises e saídas)
# e devolve o tempo final e a ocupação das máquinas.
def simula_laboratorio(config):
    # Relógio da simulação (minutos) e contador para numerar as amostras
    tempo_atual = 0.0
    contador_amostras = 0
    
    # 1. Inicialização do parque de analisadores automáticos
    # Cria um dicionário por analisador: estado e estatísticas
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
    
    # 2. Estruturas de filas utilizando o TAD Queue (definido na Secção 3)
    # Duas filas: o que vai acontecer (eventos) e quem está à espera (amostras)
    lista_eventos = criaQueue()   # Fila de Eventos Futuros (ordenada por tempo)
    fila_espera = criaQueue()     # Fila de Espera de Amostras por analisador
    
    # 3. Pré-geração de TODOS os eventos de chegada antes do ciclo de simulação
    # Antes de começar, gera todas as chegadas do turno
    t_chegada = 0.0
    while t_chegada < config["simulation_time"]:
        # Sorteia o intervalo e avança até à hora dessa chegada
        delta_t = gera_intervalo_chegada(config["lambda_rate"])
        t_chegada += delta_t
        
        contador_amostras += 1
        # Evento = (instante, tipo, id da amostra, informação extra)
        ev_chegada = (
            t_chegada,
            EVENTO_CHEGADA,
            f"A_{contador_amostras:03d}",
            {"tempo_chegada": t_chegada}
        )
        lista_eventos = enqueue_evento(lista_eventos, ev_chegada)
    
    # 4. Loop Principal de Tratamento dos Eventos (usando a interface da Queue)
    # CICLO PRINCIPAL: trata um evento de cada vez, por ordem de tempo
    while not isEmpty(lista_eventos):
        # Retira o próximo evento cronológico da cabeça da fila com dequeue()
        evento_atual = dequeue(lista_eventos)
        
        # O relógio salta diretamente para o instante deste evento
        tempo_atual = evento_atual[0]
        tipo_evento = evento_atual[1]
        id_amostra = evento_atual[2]
        info_evento = evento_atual[3] if len(evento_atual) > 3 else {}
        
        # CASO 1: chegou uma amostra
        if tipo_evento == EVENTO_CHEGADA:
            # 4.1 Procurar analisador desocupado
            maquina_livre = procuraMaquinaLivre(maquinas)
            
            # Há máquina livre: começa já (não espera)
            if maquina_livre:
                # Alocação imediata (tempo de espera nulo)
                maquina_livre["ocupada"] = True
                maquina_livre["amostra_atual"] = id_amostra
                maquina_livre["inicio_ocupacao"] = tempo_atual
                
                # Sorteia quanto tempo vai demorar
                duracao = gera_tempo_servico(config["service_distribution"], 
                                           config["mean_service_time"], 
                                           config.get("service_std_dev", 2.0))
                
                # Marca na agenda o instante em que esta análise acaba
                ev_saida = (tempo_atual + duracao, EVENTO_SAIDA, id_amostra, {
                    "id_maquina": maquina_livre["id"],
                    "tempo_chegada": tempo_atual,
                    "tempo_inicio": tempo_atual,
                    "tempo_servico": duracao
                })
                lista_eventos = enqueue_evento(lista_eventos, ev_saida)
            # Todas ocupadas: a amostra vai para a fila, guardando a hora de chegada
            else:
                # Analisadores ocupados: amostra entra na fila de espera com carimbo temporal
                nova_amostra = {"id": id_amostra, "tempo_chegada": tempo_atual}
                # Se tiver prioridade usa a fila com triagem; senão, FIFO normal
                if "prioridade" in info_evento:
                    nova_amostra["prioridade"] = info_evento["prioridade"]
                    nova_amostra["t"] = tempo_atual
                    fila_espera = enqueue_prioridade(fila_espera, nova_amostra)
                else:
                    fila_espera = enqueue(fila_espera, nova_amostra)
                
        # CASO 2: uma análise terminou
        elif tipo_evento == EVENTO_SAIDA:
            # Descobre qual foi a máquina que acabou
            id_maquina = info_evento["id_maquina"]
            maq = next(m for m in maquinas if m["id"] == id_maquina)
            
            # Atualizar estatísticas de trabalho da máquina
            # Soma o tempo trabalhado (serve para a taxa de ocupação)
            tempo_trabalho = tempo_atual - maq["inicio_ocupacao"]
            maq["tempo_total_trabalho"] += tempo_trabalho
            maq["total_processadas"] += 1
            
            # Verificar se há amostras aguardando na fila (usando isEmpty e dequeue da Secção 3)
            # Depois do fim do turno só continua a fila se drain_queue for True
            pode_processar = config.get("drain_queue", True) or (tempo_atual <= config["simulation_time"])
            if not isEmpty(fila_espera) and pode_processar:
                # A máquina pega logo na próxima amostra da fila
                proxima = dequeue(fila_espera)
                
                maq["amostra_atual"] = proxima["id"]
                maq["inicio_ocupacao"] = tempo_atual
                
                duracao = gera_tempo_servico(config["service_distribution"], 
                                           config["mean_service_time"], 
                                           config.get("service_std_dev", 2.0))
                
                ev_saida_prox = (tempo_atual + duracao, EVENTO_SAIDA, proxima["id"], {
                    "id_maquina": maq["id"],
                    "tempo_chegada": proxima["tempo_chegada"],
                    "tempo_inicio": tempo_atual,
                    "tempo_servico": duracao
                })
                lista_eventos = enqueue_evento(lista_eventos, ev_saida_prox)
            else:
                # Sem amostras na fila: máquina regressa ao estado inativo (idle)
                # Fila vazia: a máquina fica livre
                maq["ocupada"] = False
                maq["amostra_atual"] = None
    
    # 5. Cálculo das Métricas Finais
    # No fim: duração real da simulação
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


# Só corre quando executas este ficheiro diretamente (serve para testar)
if __name__ == "__main__":
    res = simula_laboratorio(config_padrao)
    print("Ocupação global:", res["taxa_ocupacao_global"], "%")
    for m in res["maquinas"]:
        print(m["id"], "processou", m["total_processadas"], "amostras")