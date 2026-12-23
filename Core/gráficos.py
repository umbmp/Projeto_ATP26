
import matplotlib.pyplot as plt
 
 
# A função grafico_evolucao_fila desenha o número de amostras em espera ao longo do tempo.
def grafico_evolucao_fila(res):
    fig, ax = plt.subplots(figsize=(10, 4))
    # historico_fila = lista de pares (instante, nº em espera). Separa em x e y
    tempos_f = [p[0] for p in res["historico_fila"]]
    tamanhos_f = [p[1] for p in res["historico_fila"]]
    # Gráfico em degraus: o valor mantém-se até ao evento seguinte
    ax.step(tempos_f, tamanhos_f, where="post", color="darkred", linewidth=1.5)
    # Linha horizontal com o comprimento médio da fila
    ax.axhline(res["comprimento_medio_fila"], color="black", linestyle="--", 
                      label=rf"Média $L_q$ = {res['comprimento_medio_fila']:.2f}")
    # Título, nomes dos eixos, legenda e grelha
    ax.set_title("1. Evolução da Fila ao Longo do Tempo")
    ax.set_xlabel("Tempo de Simulação (minutos)")
    ax.set_ylabel("Amostras em Espera")
    ax.legend()
    ax.grid(True, linestyle="--", alpha=0.5)
    plt.show()
