
# Lista vazia
def criaQueue():
    return []

# Colocar elemento no fim da fila
def enqueue(queue, elem):
    # Junta o elemento ao FIM da lista
    queue.append(elem)
    # Devolve a fila atualizada
    return queue


# Verificar se a lista está vazia
def isEmpty(queue):
    # True se não tiver elementos
    return len(queue) == 0


# Retirar e devolver o primeiro elemento da fila
def dequeue(queue):
    # Não se pode tirar nada de uma fila vazia: lança um erro
    if isEmpty(queue):
        raise IndexError("Erro: tentativa de efetuar dequeue() numa fila vazia!")
    else:
        return queue.pop(0)

# Devolver primeiro elemento da lista
def front(queue):
    if isEmpty(queue):
        raise IndexError("Erro: tentativa de consultar front() de uma fila vazia!")
    else:
        return queue[0]


# Quantos elementos estão na fila.
def size(queue):
    return len(queue)


# inserir a amostra na fila pela prioridade
def enqueue_prioridade(amostras, nova):
    i = 0
    chave_novo = (nova["prioridade"], nova["t"])
    
    while i < len(amostras) and (amostras[i]["prioridade"], amostras[i]["t"]) <= chave_novo:
        i = i + 1
    # Nova lista: amostras anteriores + nova + amostras posteriores.
    return amostras[:i] + [nova] + amostras[i:]

# Inserir um evento na lista de eventos, mantendo a ordem do tempo.
def enqueue_evento(eventos, novo):
    i = 0
    # Verificar se os eventos na lista (queue) acontecem antes (ou ao mesmo tempo) que o novo
    # evento[0] é o instante do evento
    while i < len(eventos) and eventos[i][0] <= novo[0]:
        i = i + 1
    # Nova lista: os anteriores + o novo + os posteriores.
    return eventos[:i] + [novo] + eventos[i:]