
import matplotlib.pyplot as plt

 
# A função grafico_evolucao_fila desenha o número de amostras em espera ao longo do tempo.

def grafico_evolucao_fila(res, ficheiro="evolucao_fila.png"):
    fig, ax = plt.subplots(figsize=(10, 4))
    
    tempos_f = [p[0] for p in res["historico_fila"]]
    tamanhos_f = [p[1] for p in res["historico_fila"]]


    # Gráfico em degraus: o valor mantém-se até ao evento seguinte
    ax.step(tempos_f, tamanhos_f, where="post", color="darkred", linewidth=1.5, label="Total")
    nomes = {1: ("Urgentes", "red"), 2: ("Rotina", "green")}
    for p in res["historico_prioridade"]:
        historico = res["historico_prioridade"][p]
        nome, cor = nomes[p]
        ax.step([h[0] for h in historico], [h[1] for h in historico],
            where="post", color=cor, linewidth=1, label=nome)

    ax.axhline(res["comprimento_medio_fila"], color="black", linestyle="--", 
                      label=rf"Média $L_q$ = {res['comprimento_medio_fila']:.2f}")
    # Título, nomes dos eixos, legenda e grelha
    ax.set_title("1. Evolução da Fila ao Longo do Tempo")
    ax.set_xlabel("Tempo de Simulação (minutos)")
    ax.set_ylabel("Amostras em Espera")
    ax.legend()
    ax.grid(True, linestyle="--", alpha=0.5)
    plt.show()

#mafalda 

# HISTOGRAMA: mostra quantas amostras esperaram cada intervalo de tempo.
def grafico_histograma_esperas(res, ficheiro="histograma_esperas.png"):
    # Junta numa lista o tempo de espera de cada amostra concluída
    esperas = [amostra["tempo_espera"] for amostra in res["historico"]]

    fig, ax = plt.subplots(figsize=(10, 4))
    # bins = número de barras em que os tempos são divididos
    ax.hist(esperas, bins=20, color="steelblue", edgecolor="black")
    ax.set_title("2. Histograma dos Tempos de Espera")
    ax.set_xlabel("Tempo de Espera (minutos)")
    ax.set_ylabel("Número de Amostras")
    ax.grid(True, axis="y", linestyle="--", alpha=0.5)
    fig.savefig(ficheiro, dpi=150, bbox_inches="tight")
    plt.show()


# OCUPAÇÃO: uma barra por máquina, com a percentagem de tempo a trabalhar.
def grafico_ocupacao_maquinas(res, ficheiro="ocupacao_maquinas.png"):
    nomes = [maq["id"] for maq in res["maquinas"]]
    ocupacoes = [maq["taxa_ocupacao_pct"] for maq in res["maquinas"]]

    fig, ax = plt.subplots(figsize=(10, 4))
    ax.bar(nomes, ocupacoes, color="seagreen", edgecolor="black")
    # Linha horizontal com a média de todo o laboratório
    ax.axhline(res["taxa_ocupacao_global"], color="black", linestyle="--",
               label=f"Média global = {res['taxa_ocupacao_global']:.1f}%")
    ax.set_title("3. Taxa de Ocupação dos Analisadores")
    ax.set_xlabel("Analisador")
    ax.set_ylabel("Ocupação (%)")
    ax.set_ylim(0, 100)
    ax.legend()
    fig.savefig(ficheiro, dpi=150, bbox_inches="tight")
    plt.show()

if __name__ == "__main__":
    from Core.motor import simula_laboratorio, config_padrao
 
    res = simula_laboratorio(config_padrao)
    grafico_evolucao_fila(res)
    grafico_histograma_esperas(res)
    grafico_ocupacao_maquinas(res)
