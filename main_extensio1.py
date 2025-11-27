from classe_CKY import ClasseCKY
from convertidor import ConvertidorCNF

def llegir_blocs():
    """
    Llegeix l'entrada completa de stdin i la divideix en blocs de gramàtica + paraules.
    Retorna una llista de tuples: (linies_gramatica, linies_paraules)
    """
    import sys
    entrada = sys.stdin.read().strip().splitlines()

    blocs = []
    i = 0
    while i < len(entrada):
        while i < len(entrada) and entrada[i].strip() != "Gramàtica:":
            i += 1
        if i >= len(entrada):
            break
        i += 1
        gramatica = []
        while i < len(entrada) and entrada[i].strip() != "Paraules:":
            gramatica.append(entrada[i].strip())
            i += 1
        i += 1
        paraules = []
        while i < len(entrada) and entrada[i].strip() != "Gramàtica:":
            if entrada[i].strip():
                paraules.append(entrada[i].strip())
            i += 1
        blocs.append((gramatica, paraules))
    return blocs


def processar_bloc(gramatica_linia, paraules):
    cky = ClasseCKY(simbol_inicial='S')
    cky.llegir_gramatica(gramatica_linia, paraules)

    print("\n\033[1mGramàtica:\033[0m")
    # print(cky.gramatica)
    cky.mostrar_gramatica()

    if not cky.es_cfn():
        print("\033[1;34mLa gramàtica NO està en Forma Normal de Chomsky (CNF).\033[0m\n")

        convertidor = ConvertidorCNF(cky.gramatica)
        nova_gramatica = convertidor.convertir()

        # Guardem l'objecte original per copiar les paraules
        cky_antiga = cky

        cky = ClasseCKY(simbol_inicial='S0')
        cky.gramatica = nova_gramatica
        cky.paraules = cky_antiga.paraules
        cky.paraula = cky_antiga.paraula

        # print(cky.gramatica)

        # print('aqui')

        if cky.es_cfn():
            print("\033[1;34mGramàtica convertida a CNF:\033[0m")
            cky.mostrar_gramatica()
        else:
            print('\033[1;34mConversió fallada\033[0m\n')
    else:
        print("\033[1;34mLa gramàtica està en Forma Normal de Chomsky (CNF).\033[0m\n")

    for paraula in cky.paraules:
        paraula_str = ''.join(paraula)
        print(f"\033[1mParaula: {paraula_str}\033[0m")
        es_valida, taula = cky.aplicar_CKY(paraula)
        cky.mostrar_taula(taula)
        if es_valida:
            print(f"\033[1;92m True\033[0m")
            print(f"\033[1;92m La paraula \"{paraula_str}\" PERTANY a la gramàtica.\033[0m\n")
        else:
            print(f"\033[1;91m False\033[0m")
            print(f"\033[1;91m La paraula \"{paraula_str}\" NO PERTANY a la gramàtica.\033[0m\n")


if __name__ == "__main__":
    blocs = llegir_blocs()
    for idx, (gram, paraules) in enumerate(blocs):
        print(f"\n\033[1;96m--- Processant gramàtica {idx + 1} ---\033[0m")
        processar_bloc(gram, paraules)
        print('\033[1m-----------------------------------------------------------------------------------\033[0m')
