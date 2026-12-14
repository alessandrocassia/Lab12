import networkx as nx
from database.dao import DAO

class Model:
    def __init__(self):
        """Definire le strutture dati utili"""
        self.G = nx.Graph()  # grafo non orientato e pesato
        # identity map: id del magazzino -> oggetto Magazzino
        self._id_map = {}
        for magazzino in DAO.get_magazzini():
            self._id_map[magazzino.id] = magazzino
        # soluzione migliore trovata finora dalla ricorsione
        self._best_path = []
        self._best_weight = float("inf")

    def build_weighted_graph(self, year: int):
        """
        Costruisce il grafo pesato dei magazzini considerando solo le rotte con campo `anno` <= year passato
        come argomento.
        Il peso del grafo è dato dal prodotto "distanza * fattore_strada"
        """
        self.G = nx.Graph()
        for rotta in DAO.get_rotte(year):
            if rotta.tipo_strada == "autostrada":
                fattore = 1
            elif rotta.tipo_strada == "statale":
                fattore = 1.5
            else:  # sterrata
                fattore = 2
            m1 = self._id_map[rotta.id_magazzino1]
            m2 = self._id_map[rotta.id_magazzino2]
            self.G.add_edge(m1, m2, weight=rotta.distanza * fattore)

    def get_edges_weight_min_max(self):
        """
        Restituisce min e max peso degli archi nel grafo
        :return: il peso minimo degli archi nel grafo
        :return: il peso massimo degli archi nel grafo
        """
        pesi = []
        for u, v in self.G.edges():
            pesi.append(self.G[u][v]["weight"])
        if len(pesi) == 0:
            return None, None
        return min(pesi), max(pesi)


    def count_edges_by_threshold(self, soglia):
        """
        Conta il numero di archi con peso < soglia e > soglia
        :param soglia: soglia da considerare nel conteggio degli archi
        :return minori: archi con peso < soglia
        :return maggiori: archi con peso > soglia
        """
        minori = 0
        maggiori = 0
        for u, v in self.G.edges():
            peso = self.G[u][v]["weight"]
            if peso < soglia:
                minori += 1
            elif peso > soglia:
                maggiori += 1
        return minori, maggiori


    """Implementare la parte di ricerca del cammino minimo"""

    def get_shortest_path_nx(self, soglia):
        """
        Cammino minimo con almeno 2 archi e soli archi con peso > soglia, con i metodi di NetworkX.
        :return: lista di Magazzino dal nodo di partenza al nodo finale ([] se non esiste)
        """
        # grafo con i soli archi ammessi (peso > soglia)
        H = nx.Graph()
        for u, v in self.G.edges():
            peso = self.G[u][v]["weight"]
            if peso > soglia:
                H.add_edge(u, v, weight=peso)

        best_path = []
        best_weight = float("inf")
        for s in H.nodes():
            for t in H.nodes():
                if s != t:
                    try:
                        cammino = nx.dijkstra_path(H, s, t, weight="weight")
                    except nx.NetworkXNoPath:
                        continue
                    # almeno 2 archi = almeno 3 nodi
                    if len(cammino) >= 3:
                        peso_cammino = self._peso_cammino(cammino)
                        if peso_cammino < best_weight:
                            best_weight = peso_cammino
                            best_path = cammino
        return best_path

    def _peso_cammino(self, cammino):
        """Somma dei pesi degli archi di un cammino (lista di nodi)."""
        totale = 0
        for i in range(len(cammino) - 1):
            totale += self.G[cammino[i]][cammino[i + 1]]["weight"]
        return totale

    def get_shortest_path_rec(self, soglia):
        """
        Stesso problema, risolto con un algoritmo ricorsivo (backtracking).
        :return: lista di Magazzino dal nodo di partenza al nodo finale ([] se non esiste)
        """
        self._best_path = []
        self._best_weight = float("inf")
        for nodo in self.G.nodes():
            self._ricorsione([nodo], 0, soglia)
        return self._best_path

    def _ricorsione(self, parziale, peso_parziale, soglia):
        # se il cammino parziale è già peggiore del migliore trovato, inutile proseguire
        # (i pesi sono positivi: aggiungere archi può solo peggiorarlo)
        if peso_parziale >= self._best_weight:
            return

        # almeno 2 archi = almeno 3 nodi: soluzione valida, e migliore della precedente
        if len(parziale) >= 3:
            self._best_weight = peso_parziale
            self._best_path = list(parziale)  # copia, perché parziale continua a cambiare

        ultimo = parziale[-1]
        for vicino in self.G[ultimo]:
            peso_arco = self.G[ultimo][vicino]["weight"]
            if peso_arco > soglia and vicino not in parziale:
                parziale.append(vicino)
                self._ricorsione(parziale, peso_parziale + peso_arco, soglia)
                parziale.pop()  # backtracking
