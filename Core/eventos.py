import geradores_random as gr

EVENTO_CHEGADA = "CHEGADA"
EVENTO_SAIDA = "SAIDA"

def criar_evento_chegada(tempo_chegada,contador_amostras):
    return (
        tempo_chegada,
        EVENTO_CHEGADA,
        f"A_{contador_amostras:03d}", 
        {
            "tempo_chegada": tempo_chegada,
            "prioridade": gr.gerar_prioridade()
        }
    )

def criar_evento_saida(tempo_atual,duracao,id_amostra,id_maquina_livre,prioridade):
    return (
        tempo_atual + duracao, 
        EVENTO_SAIDA, 
        id_amostra, 
        {
            "id_maquina": id_maquina_livre,
            "tempo_chegada": tempo_atual,
            "tempo_inicio": tempo_atual,
            "tempo_servico": duracao,
            "prioridade": prioridade
        }
    )