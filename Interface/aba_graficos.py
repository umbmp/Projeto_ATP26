# Parte da Pessoa 3: aba de gráficos e animação
import FreeSimpleGUI as sg
import Core.motor as motor
import Core.graficos_cenarios as gc
import Core.persistencia as pers

MAX_CAIXAS = 10
CORES = {"LIVRE": "green", "A PROCESSAR": "red", "PARADA": "orange"}


def layout_graficos():
    return [
        [sg.Button("Estudo de Gargalos", key="-GARGALOS-"), sg.Button("Comparar Cenários", key="-CENARIOS-")],
        [sg.Image(key="-IMAGEM-")]
    ]


def layout_animacao():
    caixas = [sg.Text("-", key=f"-MQ{i}-", size=(14, 3), justification="center",
                      background_color="grey", text_color="white")
              for i in range(MAX_CAIXAS)]
    return [
        [sg.Button("Simular e Animar", key="-ANIMAR-"), sg.Button("Exportar CSV", key="-CSV-")],
        [sg.Text("", key="-TEMPO-", size=(40, 1))],                                                    # minuto atual
        caixas[:5],                                                                                    # caixas 0 a 4
        caixas[5:],
        [sg.Text("", key="-FILA-", size=(80, 2))]                                                       # a fila
    ]



#Uma linha com três caixas de seleção.
def layout_extras():
    return [sg.Checkbox("Especialização HEM/BIO", key="-ESPEC-"),
            sg.Checkbox("Calibração", key="-CALIB-"),
            sg.Checkbox("Avarias", key="-AVARIAS-")]


# Junta aos parâmetros as opções escolhidas nas caixas
def le_extras(config, values):
    cfg = dict(config)                        # copia as opções
    cfg["especializacao"] = values["-ESPEC-"] # True se a caixa está marcada
    cfg["calibracao"] = values["-CALIB-"]
    cfg["avarias"] = values["-AVARIAS-"]
    return cfg                                # devolve a cópia completa


# Guarda o gráfico em PNG (exportável) e mostra-o na janela
def mostra_grafico(window, fig, nome):
    fig.savefig(nome, dpi=100)                 # grava o gráfico como imagem
    window["-IMAGEM-"].update(filename=nome)   # mostra essa imagem na janela
    window["-MENSAGEM-"].update(f"Gráfico guardado em {nome}")  # avisa


def mostra_fotografia(window, fotografia):              #Separa a fotografia nas suas três partes: minuto, número na fila e estado das máquinas.
    tempo, em_espera, estados = fotografia
    window["-TEMPO-"].update(f"Minuto {tempo:.1f}")
    for i in range(MAX_CAIXAS):
        if i < len(estados):                 #Percorre as 10 caixas e pergunta se há uma máquina para esta.
            id_maq, tipo, estado = estados[i]
            window[f"-MQ{i}-"].update(f"{id_maq} ({tipo})\n{estado}", background_color=CORES[estado])
        else:
            window[f"-MQ{i}-"].update("-", background_color="grey")
    window["-FILA-"].update(f"Amostras na fila: {em_espera}\n" + "■ " * min(em_espera, 30))


def trata_evento(window, event, values, config, estado):
    if event in ("-GARGALOS-", "-CENARIOS-", "-ANIMAR-"):
        cfg = le_extras(config, values)
        if cfg["num_maquinas"] > MAX_CAIXAS or (cfg["especializacao"] and cfg["num_maquinas"] < 2):
            window["-MENSAGEM-"].update("Usa até 10 máquinas (e pelo menos 2 com especialização).")
        elif event == "-GARGALOS-":
            mostra_grafico(window, gc.grafico_gargalos(cfg), "gargalos.png")
        elif event == "-CENARIOS-":
            mostra_grafico(window, gc.grafico_cenarios(cfg), "cenarios.png")
        else:
            estado["res"] = motor.simula_laboratorio(cfg)
            estado["i"] = 0
            estado["animar"] = True
    elif event == "-CSV-":
        if estado["res"] is None:
            window["-MENSAGEM-"].update("Primeiro faz uma simulação.")
        else:
            pers.grava_historico_csv(estado["res"]["historico"])
            window["-MENSAGEM-"].update("Guardado em historico_amostras.csv")


# Mostra o próximo "fotograma" da animação. Mostrar as fotografias uma a uma dá a sensação de movimento.
def avanca_animacao(window, estado):
    if estado["animar"]:
        fotografias = estado["res"]["fotografias"]
        if estado["i"] < len(fotografias):
            mostra_fotografia(window, fotografias[estado["i"]])
            estado["i"] = estado["i"] + 1
        else:
            estado["animar"] = False


def corre_aba(config=motor.config_padrao):
    abas = sg.TabGroup([[sg.Tab("Gráficos", layout_graficos()), sg.Tab("Animação", layout_animacao())]])
    layout = [layout_extras(), [abas], [sg.Text("", key="-MENSAGEM-", size=(70, 1))],
              [sg.Button("Sair", key="-SAIR-")]]
    window = sg.Window("Laboratório - Gráficos e Animação", layout)

    estado = {"res": None, "animar": False, "i": 0}
    stop = False
    while not stop:
        event, values = window.read(timeout=100)
        if event in (sg.WINDOW_CLOSED, "-SAIR-"):
            stop = True
        else:
            trata_evento(window, event, values, config, estado)
            avanca_animacao(window, estado)
    window.close()
