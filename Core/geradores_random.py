
import random
import math 

# Tempo que demora uma análise (aleatório)
def gera_tempo_servico(tipo_distrib, media, desvio=2.0, t_minimo=1.0):
    if tipo_distrib == "exponential":
        return max(t_minimo, random.expovariate(1.0 / media))
        
    elif tipo_distrib == "uniform":
        a = max(t_minimo, media - 3.0)
        b = media + 3.0
        return random.uniform(a, b)
        
    elif tipo_distrib == "normal":
        return max(t_minimo, random.gauss(media, desvio))
        
    return max(t_minimo, media)

# Minutos que passam até chegar a próxima amostra (aleatório)
def gera_intervalo_chegada(taxa_chegada_hora):
    taxa_minuto = taxa_chegada_hora / 60.0 # conversão de unidades
    u = random.random()
    return -math.log(1.0 - u) / taxa_minuto