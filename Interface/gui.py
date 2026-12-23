gui.py - interface gráfica
import json
 
import FreeSimpleGUI as sg
 
from Core.motor import config_padrao
 
 
# A função cria_formulario_config cria a janela com o formulário dos parâmetros da simulação.
def cria_formulario_config(config_inicial):
    # Cores da janela
    sg.theme("LightBlue")
    
    # Coluna da esquerda: os nomes dos parâmetros
    col_labels = [
        [sg.Text("Taxa de Chegada (amostras/hora):", size=(30, 1))],
        [sg.Text("Nº de Analisadores em Paralelo:", size=(30, 1))],
        [sg.Text("Distribuição de Serviço:", size=(30, 1))],
        [sg.Text("Duração Média da Análise (min):", size=(30, 1))],
        [sg.Text("Desvio-Padrão (minutos):", size=(30, 1))],
        [sg.Text("Tempo de Simulação (minutos):", size=(30, 1))],
        [sg.Text("Drenar Fila no Final (drain_queue):", size=(30, 1))]
    ]
    
    # Coluna da direita: as caixas. A key é o nome para ler o valor depois
    col_inputs = [
        [sg.InputText(str(config_inicial["lambda_rate"]), key="-LAMBDA-", size=(15, 1))],
        [sg.InputText(str(config_inicial["num_maquinas"]), key="-MAQUINAS-", size=(15, 1))],
        [sg.Combo(["normal", "exponential", "uniform"], default_value=config_inicial["service_distribution"], 
                  key="-DISTRIB-", size=(13, 1), readonly=True)],
        [sg.InputText(str(config_inicial["mean_service_time"]), key="-MEDIA_SERV-", size=(15, 1))],
        [sg.InputText(str(config_inicial["service_std_dev"]), key="-DESVIO-", size=(15, 1))],
        [sg.InputText(str(config_inicial["simulation_time"]), key="-TEMPO_SIM-", size=(15, 1))],
        [sg.Checkbox("Sim", default=config_inicial["drain_queue"], key="-DRAIN-")]
    ]
    
    # A janela é uma lista de linhas
    layout = [
        [sg.Text("Parametrização da Simulação Laboratorial", font=("Arial", 24, "bold"))],
        [sg.HorizontalSeparator()],
        [sg.Column(col_labels), sg.Column(col_inputs)],
        [sg.HorizontalSeparator()],
        [sg.Button("Guardar e Fechar", key="-SALVAR-"), sg.Button("Cancelar", key="-CANCELAR-")]
    ]
    
    # Cria e devolve a janela
    return sg.Window("Configuração do Laboratório", layout)
 
 
# A função grava_configuracao_json guarda os parâmetros num ficheiro JSON.
def grava_configuracao_json(config, caminho_ficheiro="config_laboratorio.json"):
    # Abre o ficheiro para escrever ("w"); fecha-se sozinho no fim
    with open(caminho_ficheiro, "w", encoding="utf-8") as f:
        # Escreve o dicionário no ficheiro, indentado e com acentos
        json.dump(config, f, indent=4, ensure_ascii=False)
    print(f"Configuração guardada com sucesso em '{caminho_ficheiro}'.")
 
 
# A função carrega_configuracao_json lê os parâmetros de um ficheiro JSON e devolve um dicionário.
def carrega_configuracao_json(caminho_ficheiro="config_laboratorio.json"):
    # Abre o ficheiro para ler ("r")
    with open(caminho_ficheiro, "r", encoding="utf-8") as f:
        # Converte o texto JSON outra vez em dicionário
        config = json.load(f)
    print(f"Configuração carregada com sucesso de '{caminho_ficheiro}'.")
    return config
 
 
# Só corre quando executas este ficheiro (abre a janela)
if __name__ == "__main__":
    win_cfg = cria_formulario_config(config_padrao)
 
    stop = False
 
    # Event Loop linear
    # Ciclo de eventos: fica à espera que carregues num botão
    while not stop:
        # event = botão carregado; values = conteúdo das caixas
        event, values = win_cfg.read(timeout=100) # timeout permite evitar bloqueios em execução em batch
        if event in (sg.WINDOW_CLOSED, "-CANCELAR-"):
            stop = True
        elif event == "-SALVAR-":
            stop = True
 
    # Fecha a janela
    win_cfg.close()
 
O Claude terminou a resposta
