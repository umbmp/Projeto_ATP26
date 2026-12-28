
import json
 
import FreeSimpleGUI as sg
 
from Core.motor import config_padrao, simula_laboratorio
 
 
# janela com o formulário dos parâmetros da simulação.
def cria_formulario_config(config_inicial):
    sg.theme("LightBlue")
    
    
    col_labels = [
        [sg.Text("Taxa de Chegada (amostras/hora):", size=(30, 1))],
        [sg.Text("Nº de Analisadores em Paralelo:", size=(30, 1))],
        [sg.Text("Distribuição de Serviço:", size=(30, 1))],
        [sg.Text("Duração Média da Análise (min):", size=(30, 1))],
        [sg.Text("Desvio-Padrão (minutos):", size=(30, 1))],
        [sg.Text("Tempo de Simulação (minutos):", size=(30, 1))],
        [sg.Text("Drenar Fila no Final (drain_queue):", size=(30, 1))]
    ]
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
        [sg.Button("Guardar e Fechar", key="-SALVAR-"), sg.Button("Cancelar", key="-CANCELAR-")],
        [sg.Button("Gravar Perfil", key="-GRAVAR-"), sg.Button("Carregar Perfil", key="-CARREGAR-")],   
        [sg.Button("Simular", key="-SIMULAR-"), sg.Button("Limpar", key="-LIMPAR-")]  
    ]
    
    # Cria e devolve a janela
    return sg.Window("Configuração do Laboratório", layout)
 

 
def gravar_json(config, caminho_ficheiro="config_laboratorio.json"):
    # Abre o ficheiro para escrever ("w"); fecha-se sozinho no fim
    with open(caminho_ficheiro, "w", encoding="utf-8") as f:
        # Escreve o dicionário no ficheiro, indentado e com acentos
        json.dump(config, f, indent=4, ensure_ascii=False)
    print(f"Configuração guardada com sucesso em '{caminho_ficheiro}'.")
 
def carregar_json(caminho_ficheiro="config_laboratorio.json"):
    # Abre o ficheiro para ler ("r")
    with open(caminho_ficheiro, "r", encoding="utf-8") as f:
        # Converte o texto JSON outra vez em dicionário
        config = json.load(f)
    print(f"Configuração carregada com sucesso de '{caminho_ficheiro}'.")
    return config



CAMPOS = {
    "lambda_rate": ("-LAMBDA-", float, 0.1),
    "num_maquinas": ("-MAQUINAS-", int, 1),
    "mean_service_time": ("-MEDIA_SERV-", float, 0.1),
    "service_std_dev": ("-DESVIO-", float, 0),
    "simulation_time": ("-TEMPO_SIM-", float, 1),
}
 
 

def le_configuracao(values):
    config = {}
    erros = []
    for nome, (key, tipo, minimo) in CAMPOS.items():
        try:
            valor = tipo(str(values[key]).strip().replace(",", "."))
        except ValueError:
            erros.append(f"{nome}: valor inválido ({values[key]})")
        else:
            if minimo <= valor < float("inf"):
                config[nome] = valor
            else:
                erros.append(f"{nome}: tem de ser um número >= {minimo}")
    if erros:
        raise ValueError("\n".join(erros))
    config["service_distribution"] = values["-DISTRIB-"]
    config["drain_queue"] = values["-DRAIN-"]
    return config
 
 

def preenche_formulario(janela, config):
    for nome, (key, tipo, minimo) in CAMPOS.items():
        if nome in config:
            janela[key].update(value=str(config[nome]))
    if "service_distribution" in config:
        janela["-DISTRIB-"].update(value=config["service_distribution"])
    if "drain_queue" in config:
        janela["-DRAIN-"].update(value=config["drain_queue"])
 

# Só corre quando se executa este ficheiro (abre a janela)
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
        elif event in ("-SALVAR-", "-GRAVAR-", "-CARREGAR-", "-SIMULAR-", "-LIMPAR-"):
            try:                                                  
                if event == "-SALVAR-":                           
                    gravar_json(le_configuracao(values))
                    stop = True
                elif event == "-GRAVAR-":                         
                    config = le_configuracao(values)
                    caminho = sg.popup_get_file("Gravar perfil", save_as=True,
                                                default_extension=".json",
                                                file_types=(("JSON", "*.json"),))
                    if caminho:
                        gravar_json(config, caminho)
                elif event == "-CARREGAR-":                       
                    caminho = sg.popup_get_file("Carregar perfil",
                                                file_types=(("JSON", "*.json"),))
                    if caminho:
                        preenche_formulario(win_cfg, carregar_json(caminho))
                elif event == "-SIMULAR-":                        
                    res = simula_laboratorio(le_configuracao(values))
                    sg.popup(f"Amostras concluídas: {res['total_concluidas']}",
                             f"Espera média: {res['tempo_espera_medio']:.2f} min",
                             f"Ocupação global: {res['taxa_ocupacao_global']} %",
                             title="Resultados")
                else:                                             
                    preenche_formulario(win_cfg, config_padrao)
            except (ValueError, TypeError, OSError) as erro:      
                sg.popup_error(f"Não foi possível concluir:\n{erro}")
    
    win_cfg.close()
 
