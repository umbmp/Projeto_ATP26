# Histórico por amostra em CSV

def grava_historico_csv(historico, caminho="historico_amostras.csv"):
    f = open(caminho, "w", encoding="utf-8")
    f.write("id;tipo;maquina;chegada;inicio;saida;espera;servico\n")
    for a in historico:
        f.write(f"{a['id']};{a['tipo']};{a['maquina']};{round(a['tempo_chegada'], 2)};"
                f"{round(a['tempo_inicio'], 2)};{round(a['tempo_saida'], 2)};"
                f"{round(a['tempo_espera'], 2)};{round(a['tempo_servico'], 2)}\n")
    f.close()