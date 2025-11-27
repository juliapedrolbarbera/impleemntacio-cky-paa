from itertools import product

class ConvertidorCNF:
    def __init__(self, gramatica):
        """
        Inicialitza el convertidor amb una gramàtica donada.

        Inputs:
            gramatica (dict): Gramàtica en forma de diccionari on cada clau és un no terminal
                              i el valor és una llista de produccions (tuples de símbols).

        Outputs:
            None
        """
        self.gramatica = gramatica
        self.nova_gramatica = {}
        self.aux_id = 1
        self.nou_inicial = "S0"
        self.accepta_buida = False

    def convertir(self):
        """
        Executa tots els passos necessaris per convertir la gramàtica a Forma Normal de Chomsky (FNC).

        Inputs:
            None

        Outputs:
            dict: Gramàtica equivalent en FNC.
        """
        self.afegir_nou_inicial()
        self.eliminar_unitaries()
        self.eliminar_epsilon()
        self.convertir_terminals_combinats()
        self.descompondre_produccions_llargues()
        self.evitar_S_dreta()

        produccions_s = self.nova_gramatica.get('S', [])
        self.nova_gramatica[self.nou_inicial] = list(set(produccions_s))

        if self.accepta_buida:
            self.nova_gramatica[self.nou_inicial].append(())

        for variable in self.nova_gramatica:
            if variable != self.nou_inicial:
                self.nova_gramatica[variable] = [p for p in self.nova_gramatica[variable] if p != ()]

        return self.nova_gramatica

    def afegir_nou_inicial(self):
        """
        Afegeix un nou símbol inicial (S0) amb producció a l'antic símbol inicial (S), 
        per assegurar que l'inicial no apareix a la dreta de cap producció.

        Inputs:
            None

        Outputs:
            None (modifica self.nova_gramatica)
        """
        self.nova_gramatica = {v: p.copy() for v, p in self.gramatica.items()}
        if self.nou_inicial not in self.nova_gramatica:
            self.nova_gramatica[self.nou_inicial] = [('S',)]

    def eliminar_unitaries(self):
        """
        Elimina totes les produccions unitàries del tipus A → B, on A i B són no terminals,
        substituint-les per les produccions de B.

        Inputs:
            None

        Outputs:
            None (actualitza self.nova_gramatica)
        """
        nova = {v: [] for v in self.nova_gramatica}
        unitaries = []

        for A in self.nova_gramatica:
            for p in self.nova_gramatica[A]:
                if len(p) == 1 and p[0].isupper():
                    unitaries.append((A, p[0]))
                else:
                    nova[A].append(p)

        while unitaries:
            A, B = unitaries.pop()
            for p in self.nova_gramatica.get(B, []):
                if len(p) == 1 and p[0].isupper():
                    unitaries.append((A, p[0]))
                else:
                    if p not in nova[A]:
                        nova[A].append(p)
        self.nova_gramatica = nova

    def eliminar_epsilon(self):
        """
        Elimina produccions ε (buida), i afegeix totes les combinacions possibles
        eliminant els símbols buidables en altres produccions.

        Inputs:
            None

        Outputs:
            None (actualitza self.nova_gramatica i marca si S accepta la cadena buida)
        """
        buidables = set()
        canvi = True
        while canvi:
            canvi = False
            for A, ps in self.nova_gramatica.items():
                for p in ps:
                    if p == () or all(s in buidables for s in p):
                        if A not in buidables:
                            buidables.add(A)
                            canvi = True

        self.accepta_buida = 'S' in buidables

        nova = {}
        for A, ps in self.nova_gramatica.items():
            noves_ps = set()
            for p in ps:
                if p == ():
                    continue
                pos_buidables = [i for i, s in enumerate(p) if s in buidables]
                for i in range(2 ** len(pos_buidables)):
                    p_l = list(p)
                    for j, pos in enumerate(pos_buidables):
                        if (i >> j) & 1:
                            p_l[pos] = None
                    filtrat = tuple(s for s in p_l if s)
                    if filtrat:
                        noves_ps.add(filtrat)
                noves_ps.add(p)
            nova[A] = list(noves_ps)
        self.nova_gramatica = nova

    def convertir_terminals_combinats(self):
        """
        Substitueix terminals en produccions de més d'un símbol per nous no terminals.

        Exemple: A → aB → A → X1 B, on X1 → a

        Inputs:
            None

        Outputs:
            None (modifica self.nova_gramatica, afegint nous no terminals)
        """
        nova = {}
        substituts = {}

        for A, ps in self.nova_gramatica.items():
            nova[A] = []
            for p in ps:
                if len(p) == 1 and p[0].islower():
                    nova[A].append(p)
                    continue
                nova_p = []
                for s in p:
                    if s.islower():
                        if s not in substituts:
                            nom = f"X{self.aux_id}"
                            self.aux_id += 1
                            substituts[s] = nom
                        nova_p.append(substituts[s])
                    else:
                        nova_p.append(s)
                nova[A].append(tuple(nova_p))

        for t, nt in substituts.items():
            nova[nt] = [(t,)]

        self.nova_gramatica = nova

    def descompondre_produccions_llargues(self):
        """
        Converteix produccions de longitud > 2 en una sèrie de produccions binàries.

        Exemple: A → B C D → A → B Y1, Y1 → C D

        Inputs:
            None

        Outputs:
            None (actualitza self.nova_gramatica amb noves variables auxiliars)
        """
        nova = {}
        for A, ps in self.nova_gramatica.items():
            nova[A] = []
            for p in ps:
                if len(p) <= 2:
                    nova[A].append(p)
                else:
                    symbols = list(p)
                    last = symbols[0]
                    for i in range(1, len(symbols) - 1):
                        nou = f"Y{self.aux_id}"
                        self.aux_id += 1
                        nova[nou] = [(last, symbols[i])]
                        last = nou
                    nova[A].append((last, symbols[-1]))
        self.nova_gramatica.update(nova)

    def evitar_S_dreta(self):
        """
        Elimina produccions que tenen el nou símbol inicial (S0) a la dreta.

        Inputs:
            None

        Outputs:
            None (filtra produccions de self.nova_gramatica)
        """
        for A in self.nova_gramatica:
            self.nova_gramatica[A] = [
                p for p in self.nova_gramatica[A] if self.nou_inicial not in p
            ]
