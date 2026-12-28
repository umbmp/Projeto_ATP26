# Dashboard: janela com os indicadores (KPIs) da simulação (enunciado, secção 6.3).
# Baseado nos cartões com sg.Frame da aula.

import FreeSimpleGUI as sg


# Um cartão é uma moldura (sg.Frame) com o título em cima e o valor lá dentro
def cria_cartao_kpi(titulo: str, valor: str):
    texto = sg.Text(valor, font=("Arial", 16, "bold"), size=(12, 1),
                    justification="center", text_color="#10375c")
    return sg.Frame(titulo, [[texto]], title_color="#10375c", border_width=2)


# Constrói o desenho da janela. Cada lista dentro do layout é uma linha.
def cria_layout_dashboard(metricas: dict) -> list:
    # f"{valor:.2f}" escreve o número com 2 casas decimais
    linha_amostras = [
        cria_cartao_kpi("Amostras Recebidas", f"{metricas['total_recebidas']}"),
        cria_cartao_kpi("Amostras Concluídas", f"{metricas['total_concluidas']}"),
        cria_cartao_kpi("Sem Esperar", f"{metricas['pct_sem_espera']:.1f} %"),
        cria_cartao_kpi("Ocupação Global", f"{metricas['taxa_ocupacao_global']:.1f} %")
    ]
    linha_tempos = [
        cria_cartao_kpi("Espera Média", f"{metricas['tempo_espera_medio']:.2f} min"),
        cria_cartao_kpi("Espera Máxima", f"{metricas['tempo_maximo_espera']:.2f} min"),
        cria_cartao_kpi("Turnaround Médio", f"{metricas['tempo_medio_resposta']:.2f} min")
    ]
    linha_fila = [
        cria_cartao_kpi("Fila Média (Lq)", f"{metricas['comprimento_medio_fila']:.2f}"),
        cria_cartao_kpi("Pico da Fila", f"{metricas['pico_fila']}")
    ]

    # Um cartão por máquina (funciona com qualquer número de máquinas)
    linha_maquinas = []
    for id_maquina, ocupacao in metricas["ocupacao_maquinas"].items():
        linha_maquinas.append(cria_cartao_kpi(id_maquina, f"{ocupacao:.1f} %"))

    return [
        [sg.Text("Dashboard de Desempenho", font=("Arial", 18, "bold"))],
        linha_amostras,
        linha_tempos,
        linha_fila,
        [sg.Text("Ocupação por analisador", font=("Arial", 12, "bold"))],
        # A coluna com barra de deslocamento serve para quando há muitas máquinas
        [sg.Column([linha_maquinas], scrollable=True,
                   vertical_scroll_only=False, size=(700, 90))],
        [sg.Button("Fechar", key="-FECHAR-")]
    ]


# Abre a janela e espera até o utilizador a fechar
def mostra_dashboard(metricas: dict) -> None:
    janela = sg.Window("Dashboard do Laboratório", cria_layout_dashboard(metricas))

    stop = False
    while not stop:
        event, values = janela.read()
        if event in (sg.WINDOW_CLOSED, "-FECHAR-"):
            stop = True

    janela.close()
