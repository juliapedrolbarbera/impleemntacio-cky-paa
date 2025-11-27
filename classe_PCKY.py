from pytokr import items, item

class ClassePCKY:
    def __init__(self):
        """
        Inicialitza la classe amb una gramàtica buida i una llista buida de paraules.

        Inputs:
            Cap.

        Outputs:
            Cap (atributs inicialitzats: gramatica, paraules).
        """
        self.gramatica = {}
        self.paraules = []
        
    def carregar_gramatica_des_llistes(self, linies_gramatica, linies_paraules):
        """
        Carrega una gramàtica probabilística i una llista de paraules a partir de llistes de cadenes.

        Inputs:
            - linies_gramatica: llista de cadenes amb produccions (ex: "S -> AB [0.9]").
            - linies_paraules: llista de cadenes, cada una representant una paraula (ex: "abba").

        Outputs:
            - Inicialitza self.gramatica i self.paraules amb les dades carregades.
        """
        self.gramatica = {}
        for linia in linies_gramatica:
            if not linia.strip():
                continue
            if '->' not in linia:
                raise ValueError(f"Línia de gramàtica incorrecta: {linia}")
            esquerra, dreta_prob = linia.split('->', 1)
            esquerra = esquerra.strip()
            dreta_prob = dreta_prob.strip()

            if '[' not in dreta_prob or ']' not in dreta_prob:
                raise ValueError(f"Línia sense probabilitat correcta: {linia}")
            dreta, prob_str = dreta_prob.split('[')
            dreta = dreta.strip()
            prob = float(prob_str.strip(' ]'))

            produccio = tuple(dreta) if dreta != 'ε' else ()

            if esquerra not in self.gramatica:
                self.gramatica[esquerra] = []
            self.gramatica[esquerra].append((produccio, prob))

        self.paraules = [list(p) for p in linies_paraules if p.strip()]

    def mostrar_gramatica(self):
        """
        Mostra per pantalla la gramàtica carregada en format llegible.

        Inputs:
            Cap.

        Outputs:
            Cap. Mostra la sortida per pantalla.
        """
        for variable in sorted(self.gramatica.keys()):
            produccions = self.gramatica[variable]
            parts = []
            for prod, prob in produccions:
                dreta = "ε" if prod == () else "".join(prod)
                parts.append(f"{dreta} [{prob}]")
            produccions_str = " | ".join(parts)
            print(f"{variable} -> {produccions_str}")
        print()

    def es_cnf(self):
        """
        Comprova si la gramàtica està en Forma Normal de Chomsky (CNF).

        Inputs:
            Cap.

        Outputs:
            - bool: True si està en CNF, False altrament.
        """
        apareix_S_dreta = False
        for esquerra, produccions in self.gramatica.items():
            suma_probs = 0.0
            for prod, prob in produccions:
                suma_probs += prob
                if len(prod) == 0:
                    if esquerra != 'S':
                        return False
                elif len(prod) == 1:
                    if not prod[0].islower():
                        return False
                elif len(prod) == 2:
                    if not (prod[0].isupper() and prod[1].isupper()):
                        return False
                    if 'S' in prod:
                        apareix_S_dreta = True
                else:
                    return False
            if abs(suma_probs - 1.0) > 1e-6:
                return False
        if any(len(prod) == 0 for prod, _ in self.gramatica.get('S', [])) and apareix_S_dreta:
            return False
        return True

    def aplicar_PCKY(self, paraula):
        """
        Aplica l'algorisme probabilístic PCKY per analitzar una paraula.

        Inputs:
            - paraula: llista de caràcters representant la paraula (ex: ['a', 'b', 'a']).

        Outputs:
            - acceptada (bool): True si la paraula pot derivar-se des de 'S'.
            - taula: matriu de derivacions PCKY amb probabilitats i backpointers.
            - prob_total (float): probabilitat total de derivació.
        """
        n = len(paraula)
        if n == 0:
            for prod, prob in self.gramatica.get('S', []):
                if len(prod) == 0:
                    return True, [[{'S': [(prob, '')]}]], prob
            return False, [], 0.0

        taula = [[{} for _ in range(n)] for _ in range(n)]

        for i, terminal in enumerate(paraula):
            for variable, produccions in self.gramatica.items():
                for prod, prob in produccions:
                    if len(prod) == 1 and prod[0] == terminal:
                        taula[i][i].setdefault(variable, []).append((prob, terminal))

        for mida in range(2, n + 1):
            for i in range(n - mida + 1):
                j = i + mida - 1
                for k in range(i, j):
                    for variable, produccions in self.gramatica.items():
                        for prod, prob_prod in produccions:
                            if len(prod) == 2:
                                B, C = prod
                                if B in taula[i][k] and C in taula[k + 1][j]:
                                    for prob_B, back_B in taula[i][k][B]:
                                        for prob_C, back_C in taula[k + 1][j][C]:
                                            total_prob = prob_prod * prob_B * prob_C
                                            nova_derivacio = (total_prob, (k, B, C, back_B, back_C))
                                            entrada_nova = (k, B, C)
                                            actuals = taula[i][j].setdefault(variable, [])
                                            for idx, (prob_exist, back_exist) in enumerate(actuals):
                                                if isinstance(back_exist, tuple) and back_exist[:3] == entrada_nova:
                                                    actuals[idx] = (prob_exist + total_prob, back_exist)
                                                    break
                                            else:
                                                actuals.append(nova_derivacio)
                                            print(f"Derivació: {variable} → {B} {C} amb prob {total_prob}")
        derivacions_S = taula[0][n - 1].get('S', [])
        if not derivacions_S:
            return False, taula, 0.0

        prob_total = sum(prob for prob, _ in derivacions_S)
        return True, taula, prob_total

    def mostrar_arbre(self, taula, i, j, variable):
        """
        Reconstrueix i retorna l'arbre de derivació amb màxima probabilitat.

        Inputs:
            - taula: matriu de derivacions generada per aplicar_PCKY.
            - i, j (int): posicions de la paraula.
            - variable (str): símbol no terminal a expandir (normalment 'S').

        Outputs:
            - arbre: estructura d'arbre amb derivacions i probabilitats.
        """
        millor = max(taula[i][j][variable], key=lambda x: x[0])
        return self._construir_arbre(taula, i, j, variable, millor)

    def _construir_arbre(self, taula, i, j, variable, derivacio):
        """
        Construeix recursivament un arbre de derivació.

        Inputs:
            - taula: matriu de derivacions.
            - i, j (int): posicions d'inici i final del fragment.
            - variable (str): símbol actual.
            - derivacio: tupla (probabilitat, informació de backpointer).

        Outputs:
            - arbre: tupla amb la derivació completa.
        """
        prob, info = derivacio
        if isinstance(info, str):
            return (variable, info, prob)
        else:
            k, B, C, back_B, back_C = info
            deriv_B = next(d for d in taula[i][k][B] if d[1] == back_B)
            deriv_C = next(d for d in taula[k + 1][j][C] if d[1] == back_C)
            arbre_esquerra = self._construir_arbre(taula, i, k, B, deriv_B)
            arbre_dreta = self._construir_arbre(taula, k + 1, j, C, deriv_C)
            return (variable, arbre_esquerra, arbre_dreta, prob)

    def imprimir_arbre(self, arbre, nivell=0):
        """
        Imprimeix l'arbre de derivació en format llegible amb indentació.

        Inputs:
            - arbre: estructura d’arbre retornada per mostrar_arbre().
            - nivell (int): indentació actual per a la impressió (ús intern recursiu).

        Outputs:
            - Mostra l'arbre per pantalla.
        """
        if isinstance(arbre, tuple):
            if len(arbre) == 3 and isinstance(arbre[1], str):
                print("  " * nivell + f"{arbre[0]} -> '{arbre[1]}' [{arbre[2]}]")
            else:
                print("  " * nivell + f"{arbre[0]} [{arbre[-1]}]")
                for part in arbre[1:-1]:
                    self.imprimir_arbre(part, nivell + 1)
