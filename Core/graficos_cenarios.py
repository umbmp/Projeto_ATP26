# Parte 3: estudo de gargalos e comparação de cenários
import random
import matplotlib.pyplot as plt
import Core.motor as motor

def tempo_espera_medio(historico):
    total = 0.0
    for a in historico:
        total += a["tempo_espera"]
    media = 0.0
    if len(historico) > 0:
        media = total / len(historico)
    return media

# Espera média em 3 simulações (sementes diferentes), para não depender da sorte
def media_espera(config):
    cfg = dict(config)
    cfg["drain_queue"] = True         #Copia as opções e liga o "esvaziar a fila" na cópia. Assim, as amostras que ficaram à espera no fim do turno também entram na média.
    sementes = [10, 20, 30]           #Partindo do mesmo número, saem sempre os mesmos sorteios. o gráfico nao esta sempre a mudar
    total = 0.0
    for s in sementes:
        random.seed(s)
        res = motor.simula_laboratorio(cfg)
        total += tempo_espera_medio(res["historico"])
    random.seed()                    ##random.seed(numero) serve simplesmente para pôr o marcador sempre na mesma página desse livro de números
    return total / len(sementes)

#Para que serve: mostra quanto aumenta a espera quando chegam mais amostras por hora
def grafico_gargalos(config):
    taxas = list(range(10, 61, 5))                                 #Enunciado: taxa de chegada lamda varia de 10 até 60 amostras/hora.
    esperas = []
    for taxa in taxas:
        cfg = dict(config)
        cfg["lambda_rate"] = taxa
        esperas.append(media_espera(cfg))

    fig, ax = plt.subplots(figsize=(8, 4))                         #As taxas vão para o eixo horizontal e as esperas para o vertical. Cada par é um ponto, e os pontos são unidos por uma linha cor de laranja.
    ax.plot(taxas, esperas, marker="o", color="darkorange")
    if not config.get("especializacao", False):                    #só entra no if quando o valor for False
        capacidade = config["num_maquinas"] * 60.0 / config["mean_service_time"]        #quantas amostras por hora o laboratório aguenta no máximo se estiver sempre a trabalhar
        ax.axvline(capacidade, color="red", linestyle=":", label=f"Capacidade ({capacidade:.0f} amostras/h)")
        ax.legend()
    ax.set_title("Estudo de Gargalos")
    ax.set_xlabel("Taxa de chegada (amostras/hora)")
    ax.set_ylabel("Espera média (min)")
    ax.grid(True, linestyle="--", alpha=0.5)                        #Liga a grelha de fundo (True)
    return fig


# 3 analisadores convencionais contra 2 rápidos (5 min por análise: suposição)
def grafico_cenarios(config):
    convencional = dict(config)
    convencional["especializacao"] = False
    convencional["num_maquinas"] = 3
    rapido = dict(convencional)
    rapido["num_maquinas"] = 2
    rapido["mean_service_time"] = 5.0

    nomes = [f"3 convencionais ({convencional['mean_service_time']:.0f} min)", "2 rápidos (5 min)"]
    esperas = [media_espera(convencional), media_espera(rapido)]

    fig, ax = plt.subplots(figsize=(8, 4))
    barras = ax.bar(nomes, esperas, color=["steelblue", "seagreen"])
    for b in barras:
        ax.text(b.get_x() + b.get_width() / 2, b.get_height(), f"{b.get_height():.1f} min", ha="center", va="bottom")    # "n de casas decimais"f
    ax.set_title(f"Comparação de cenários ({config['lambda_rate']:.0f} amostras/h)")
    ax.set_ylabel("Espera média (min)")
    return fig