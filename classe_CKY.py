from pytokr import items, item

class ClasseCKY:
    def __init__(self, simbol_inicial='S'):
        """
        Constructor de la classe.

        Inputs:
            simbol_inicial (str): símbol inicial de la gramàtica (per defecte 'S').

        Outputs:
            None
        """
        self.gramatica = {}
        self.variables_epsilon = set()
        self.simbol_inicial = simbol_inicial

    def llegir_gramatica(self, gramatica_linia, paraules_linia):
        """
        Llegeix la gramàtica i les paraules des d'una entrada en forma de línies de text.

        Inputs:
            gramatica_linia (list[str]): línies que contenen produccions de la gramàtica.
            paraules_linia (list[str]): línies amb les paraules a analitzar.

        Outputs:
            None (modifica self.gramatica i self.paraula)
        """
        self.gramatica = {}
        self.paraules = []

        i = 0
        while i < len(gramatica_linia):
            linia = gramatica_linia[i].strip()

            if linia.isdigit():
                num_produccions = int(linia)
                i += 1
                for _ in range(num_produccions):
                    parts = gramatica_linia[i].strip().split("->")
                    esquerra = parts[0].strip()
                    dreta = parts[1].strip()
                    if dreta == "E":
                        produccio = ()
                    elif len(dreta) == 1 or dreta.islower():
                        produccio = (dreta,)
                    else:
                        produccio = tuple(dreta)
                    if esquerra not in self.gramatica:
                        self.gramatica[esquerra] = []
                    self.gramatica[esquerra].append(produccio)
                    i += 1
            else:
                i += 1

        for linia in paraules_linia:
            linia = linia.strip()
            if linia == "E":
                self.paraules.append([])
            else:
                self.paraules.append(list(linia))

        self.paraula = self.paraules[0] if self.paraules else []

    def mostrar_gramatica(self):
        """
        Mostra per pantalla la gramàtica llegida en format llegible.

        Inputs:
            None

        Outputs:
            None (fa print)
        """
        for variable in sorted(self.gramatica.keys()):
            produccions = self.gramatica[variable]
            parts = []
            for prod in produccions:
                if prod == ():  # epsilon
                    parts.append("ε")
                else:
                    parts.append("".join(prod))
            produccions_str = " | ".join(parts)
            print(f"  {variable} → {produccions_str}")
        print()

    def mostrar_taula(self, taula):
        """
        Mostra la taula CKY en format llegible.

        Inputs:
            taula (list[list[list[str]]]): taula CKY triangular amb variables per cel·la.

        Outputs:
            None (fa print)
        """
        if not taula:
            print("\033[1mTaula CKY buida (paraula buida).\033[0m")
            return

        print("\033[1mTaula CKY:\033[0m")
        n = len(taula)

        # Convertim cada cel·la en una cadena
        taula_str = []
        amplades = [[0]*n for _ in range(n)]

        for i in range(n):
            fila = []
            for j in range(n):
                if j < i:
                    cella = ""
                else:
                    cella = ", ".join(taula[i][j]) if taula[i][j] else ""
                fila.append(cella)
                amplades[i][j] = len(cella)
            taula_str.append(fila)

        amplada_col = [0] * n
        for j in range(n):
            max_len = 0
            for i in range(j + 1):
                max_len = max(max_len, amplades[i][j])
            amplada_col[j] = max(max_len, 3) + 2

        def linia_separadora():
            return "-" + "-".join("-" * amplada_col[j] for j in range(n)) + "-"

        for i in range(n):
            print(linia_separadora())
            fila = "|"
            for j in range(n):
                if j < i:
                    contingut = ""
                else:
                    contingut = taula_str[i][j]
                fila += contingut.center(amplada_col[j]) + "|"
            print(fila)
        print(linia_separadora())

    def es_cfn(self):
        """
        Comprova si la gramàtica està en Forma Normal de Chomsky (FNC).

        Inputs:
            None

        Outputs:
            bool: True si compleix FNC, False en cas contrari.
        """
        apareix_S_dreta = False

        for esquerra, produccions in self.gramatica.items():
            for dreta in produccions:
                if len(dreta) == 0:
                    if esquerra != self.simbol_inicial:
                        return False
                elif len(dreta) == 1:
                    simbol = dreta[0]
                    if not simbol.islower():
                        return False
                elif len(dreta) == 2:
                    if not (dreta[0].isupper() and dreta[1].isupper()):
                        return False
                    if self.simbol_inicial in dreta:
                        apareix_S_dreta = True
                else:
                    return False

        if () in self.gramatica.get(self.simbol_inicial, []) and apareix_S_dreta:
            return False

        return True

    def aplicar_CKY(self, paraula):
        """
        Aplica l'algorisme CKY a una paraula donada.

        Inputs:
            paraula (list[str]): llista de símbols terminals (caràcters) de la paraula.

        Outputs:
            (bool, list): 
                - bool: True si la paraula és acceptada per la gramàtica, False altrament.
                - list: taula CKY generada durant l'algorisme.
        """
        longitut = len(paraula)

        if longitut == 0:
            return () in self.gramatica.get(self.simbol_inicial, []), []

        # Inicialitzem taula triangular buida
        taula = [[[] for _ in range(longitut)] for _ in range(longitut)]

        # Cas base: terminals
        for i in range(longitut):
            actual = paraula[i]
            for variable, produccions in self.gramatica.items():
                for prod in produccions:
                    if len(prod) == 1 and actual == prod[0]:
                        taula[i][i].append(variable)

        # Cas recursiu: combinacions
        for mida in range(1, longitut):
            for inici in range(longitut - mida):
                final = inici + mida
                for separador in range(mida):
                    esquerra = taula[inici][inici + separador]
                    dreta = taula[inici + separador + 1][final]

                    for v1 in esquerra:
                        for v2 in dreta:
                            parella = (v1, v2)
                            for variable, produccions in self.gramatica.items():
                                if parella in produccions:
                                    if variable not in taula[inici][final]:
                                        taula[inici][final].append(variable)

        return self.simbol_inicial in taula[0][-1], taula
