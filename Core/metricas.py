# serve para chamar a função, não sei se é necessário aqui talvez seja noutra pasta
import importlib

graficos = importlib.import_module("Core.gráficos")

res.update(metricas)                   # junta as métricas aos resultados
graficos.grafico_evolucao_fila(res)    # abre o gráfico da fila

# Métricas de desempenho do laboratório (enunciado, secção 4).
# Todas as funções usam os resultados devolvidos por simula_laboratorio.


# ESPERA: quanto tempo as amostras ficaram na fila antes de entrar numa máquina.
# historico é uma lista de dicionários, um por cada amostra concluída.
def metricas_espera(historico: list) -> dict:
    """Tempo médio e máximo de espera (min) e % de amostras atendidas sem esperar."""
    # Começamos tudo a zero e vamos atualizando amostra a amostra
    soma = 0.0
    maximo = 0.0
    sem_espera = 0
    for amostra in historico:
        espera = amostra["tempo_espera"]
        soma = soma + espera
        # Se esta espera é a maior vista até agora, passa a ser o máximo
        if espera > maximo:
            maximo = espera
        # Espera 0 quer dizer que havia uma máquina livre quando a amostra chegou
        if espera == 0:
            sem_espera = sem_espera + 1

    # O if evita dividir por zero quando não há amostras
    media = 0.0
    pct_sem_espera = 0.0
    if len(historico) > 0:
        media = soma / len(historico)
        pct_sem_espera = sem_espera / len(historico) * 100

    return {
        "tempo_medio_espera": media,
        "tempo_maximo_espera": maximo,
        "pct_sem_espera": pct_sem_espera
    }


# TURNAROUND: tempo total da amostra no laboratório (fila + análise).
def tempo_medio_resposta(historico: list) -> float:
    """Turnaround médio (min): desde a chegada até ao fim da análise."""
    soma = 0.0
    for amostra in historico:
        soma = soma + (amostra["tempo_saida"] - amostra["tempo_chegada"])

    media = 0.0
    if len(historico) > 0:
        media = soma / len(historico)
    return media


# FILA: não se pode fazer a média simples dos tamanhos, porque alguns duram
# mais tempo que outros. Exemplo: 0 amostras durante 8 min e 5 amostras
# durante 2 min dá (0*8 + 5*2) / 10 = 1 amostra em média (e não 2,5).
def metricas_fila(historico_fila: list, tempo_total: float) -> dict:
    """Comprimento médio da fila ponderado pelo tempo (Lq) e pico máximo.

    historico_fila é uma lista de pares (instante, amostras em espera).
    Cada valor mantém-se até ao instante do par seguinte.
    """
    # area = soma de (amostras em espera x minutos que esse número durou)
    area = 0.0
    pico = 0
    for i in range(len(historico_fila)):
        instante, em_espera = historico_fila[i]

        # Este valor dura até ao registo seguinte (o último dura até ao fim)
        fim = tempo_total
        if i + 1 < len(historico_fila):
            fim = historico_fila[i + 1][0]

        # só conta o tempo até ao fim da simulação
        duracao = min(fim, tempo_total) - min(instante, tempo_total)
        area = area + em_espera * duracao

        if em_espera > pico:
            pico = em_espera

    # Lq = área a dividir pelo tempo total da simulação
    media = 0.0
    if tempo_total > 0:
        media = area / tempo_total

    return {
        "comprimento_medio_fila": media,
        "pico_fila": pico
    }


# OCUPAÇÃO: cria um dicionário do tipo {"MQ_1": 85.2, "MQ_2": 82.3, ...}
def ocupacao_por_maquina(maquinas: list) -> dict:
    """Taxa de ocupação (%) de cada analisador, já calculada pelo motor."""
    ocupacoes = {}
    for maq in maquinas:
        ocupacoes[maq["id"]] = maq["taxa_ocupacao_pct"]
    return ocupacoes


# FUNÇÃO PRINCIPAL: é a única que precisas de chamar de fora.
# Recebe os resultados da simulação e usa todas as funções de cima.
def calcula_metricas(res: dict) -> dict:
    """Junta todas as métricas num único dicionário."""
    historico = res["historico"]

    metricas = {
        "total_recebidas": res["total_recebidas"],
        "total_concluidas": len(historico),
        "tempo_medio_resposta": tempo_medio_resposta(historico),
        "taxa_ocupacao_global": res["taxa_ocupacao_global"],
        "ocupacao_maquinas": ocupacao_por_maquina(res["maquinas"])
    }
    # update junta ao dicionário as chaves devolvidas pelas outras funções
    metricas.update(metricas_espera(historico))
    metricas.update(metricas_fila(res["historico_fila"], res["tempo_final_simulado"]))
    return metricas
