from database.DB_connect import DBConnect
from model.magazzino import Magazzino
from model.rotta import Rotta

class DAO:
    """
    Implementare tutte le funzioni necessarie a interrogare il database.
    """
    @staticmethod
    def get_magazzini():
        cnx = DBConnect.get_connection()
        if cnx is None:
            print("Connessione al database fallita")
            return []

        cursor = cnx.cursor(dictionary=True)
        query = """SELECT id, nome, citta, superficie, capienza, attivo
                   FROM magazzino"""
        cursor.execute(query)
        result = []
        for row in cursor:
            result.append(Magazzino(row["id"], row["nome"], row["citta"],
                                    row["superficie"], row["capienza"], row["attivo"]))
        cursor.close()
        cnx.close()
        return result

    @staticmethod
    def get_rotte(anno):
        cnx = DBConnect.get_connection()
        if cnx is None:
            print("Connessione al database fallita")
            return []

        cursor = cnx.cursor(dictionary=True)
        query = """SELECT id, id_magazzino1, id_magazzino2, distanza, tipo_strada, anno
                   FROM rotta
                   WHERE anno <= %s"""
        cursor.execute(query, (anno,))
        result = []
        for row in cursor:
            # distanza arriva dal database come Decimal: la converto in float
            result.append(Rotta(row["id"], row["id_magazzino1"], row["id_magazzino2"],
                                float(row["distanza"]), row["tipo_strada"], row["anno"]))
        cursor.close()
        cnx.close()
        return result