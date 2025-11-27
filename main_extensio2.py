from classe_PCKY import ClassePCKY

def llegir_blocs():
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

        # SALTAR la línia del nombre de regles
        if i < len(entrada) and entrada[i].strip().isdigit():
            i += 1

        gramatica = []
        while i < len(entrada) and entrada[i].strip() != "Paraules:":
            if entrada[i].strip():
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

def processar_bloc(gramatica, paraules):
    pcky = ClassePCKY()
    pcky.carregar_gramatica_des_llistes(gramatica, paraules)

    print("\n\033[1mGramàtica:\033[0m")
    pcky.mostrar_gramatica()

    if not pcky.es_cnf():
        print("\033[1;34mLa gramàtica NO està en Forma Normal de Chomsky (CNF).\033[0m\n")
        # Aquí pots posar el convertidor si el tens

    else:
        print("\033[1;34mLa gramàtica està en Forma Normal de Chomsky (CNF).\033[0m\n")

    for paraula in pcky.paraules:
        paraula_str = ''.join(paraula)
        print(f"\033[1mParaula: {paraula_str}\033[0m")
        es_valida, taula, prob = pcky.aplicar_PCKY(paraula)
        # pcky.mostrar_taula(taula)  # si tens la funció definida
        if es_valida:
            print(f"\033[1;92m True\033[0m")
            print(f"\033[1;92m La paraula \"{paraula_str}\" PERTANY a la gramàtica.\033[0m\n")
            print(f"\033[1;92m Probabilitat total: {prob}\033[0m\n")
        else:
            print(f"\033[1;91m False\033[0m")
            print(f"\033[1;91m La paraula \"{paraula_str}\" NO PERTANY a la gramàtica.\033[0m\n")

if __name__ == "__main__":
    blocs = llegir_blocs()
    for idx, (gram, paraules) in enumerate(blocs):
        print(f"\n\033[96m--- Processant gramàtica {idx + 1} ---\033[0m")
        processar_bloc(gram, paraules)
        print('\033[1m-----------------------------------------------------------------------------------\033[0m')
