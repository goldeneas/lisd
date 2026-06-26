import unittest
from inference.db.src.word_dao import WordDAOMySQL
from inference.db.src.db_manager import DBManagerMySQL

class WordDAOTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        DBManagerMySQL.initDatabase()

    @classmethod
    def tearDownClass(cls):
        pass

    def setUp(self):
        # Pulisci le tabelle prima di ogni test
        with DBManagerMySQL.getConnection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("SET FOREIGN_KEY_CHECKS = 0;")
                cursor.execute("TRUNCATE TABLE word;")
                cursor.execute("TRUNCATE TABLE hierarchy;")
                cursor.execute("TRUNCATE TABLE category;")
                cursor.execute("SET FOREIGN_KEY_CHECKS = 1;")
            conn.commit()

    def tearDown(self):
        pass

    def _inserisci_categoria_helper(self, nome_categoria: str):
        # Metodo di supporto per inserire categorie senza dover far uso di CategoryDAO
        with DBManagerMySQL.getConnection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("INSERT INTO category (name) VALUES (%s)", (nome_categoria,))
            conn.commit()

    # Test per il metodo select_by_id

    def test_select_by_id_parametri_nulli_o_vuoti_ritorna_none(self):
        self.assertIsNone(WordDAOMySQL.select_by_id(None, "Categoria"))
        self.assertIsNone(WordDAOMySQL.select_by_id("Token", None))
        self.assertIsNone(WordDAOMySQL.select_by_id("", "Categoria"))
        self.assertIsNone(WordDAOMySQL.select_by_id("Token", ""))

    def test_select_by_id_record_esistente_ritorna_word(self):
        self._inserisci_categoria_helper("Verbi")
        WordDAOMySQL.insert("Andare", "Verbi")
        
        risultato = WordDAOMySQL.select_by_id("Andare", "Verbi")
        
        self.assertIsNotNone(risultato)
        self.assertEqual(risultato.token, "Andare")
        self.assertEqual(risultato.category, "Verbi")

    def test_select_by_id_record_inesistente_ritorna_none(self):
        self._inserisci_categoria_helper("Aggettivi")
        
        risultato = WordDAOMySQL.select_by_id("Bello", "Aggettivi")
        
        self.assertIsNone(risultato)

    # Test per il metodo select_all

    def test_select_all_db_vuoto_ritorna_lista_vuota(self):
        risultato = WordDAOMySQL.select_all()
        
        self.assertEqual(len(risultato), 0)

    def test_select_all_db_popolato_ritorna_lista_completa(self):
        self._inserisci_categoria_helper("Nomi")
        WordDAOMySQL.insert("Casa", "Nomi")
        WordDAOMySQL.insert("Albero", "Nomi")
        
        risultato = WordDAOMySQL.select_all()
        
        self.assertEqual(len(risultato), 2)

    # Test per il metodo select_all_of_category

    def test_select_all_of_category_parametro_nullo_o_vuoto_ritorna_lista_vuota(self):
        risultato_none = WordDAOMySQL.select_all_of_category(None)
        risultato_vuoto = WordDAOMySQL.select_all_of_category("")
        
        self.assertEqual(len(risultato_none), 0)
        self.assertEqual(len(risultato_vuoto), 0)

    def test_select_all_of_category_categoria_con_word_ritorna_lista(self):
        self._inserisci_categoria_helper("Colori")
        self._inserisci_categoria_helper("Animali")
        WordDAOMySQL.insert("Rosso", "Colori")
        WordDAOMySQL.insert("Blu", "Colori")
        WordDAOMySQL.insert("Cane", "Animali")
        
        risultato_colori = WordDAOMySQL.select_all_of_category("Colori")
        
        self.assertEqual(len(risultato_colori), 2)
        self.assertEqual(risultato_colori[0].category, "Colori")
        self.assertEqual(risultato_colori[1].category, "Colori")

    def test_select_all_of_category_categoria_senza_word_ritorna_lista_vuota(self):
        self._inserisci_categoria_helper("Mobili")
        
        risultato = WordDAOMySQL.select_all_of_category("Mobili")
        
        self.assertEqual(len(risultato), 0)

    # Test per il metodo insert

    def test_insert_parametri_nulli_o_vuoti_nessun_inserimento_eseguito(self):
        self._inserisci_categoria_helper("Strumenti")
        
        WordDAOMySQL.insert(None, "Strumenti")
        WordDAOMySQL.insert("Chitarra", None)
        WordDAOMySQL.insert("", "Strumenti")
        WordDAOMySQL.insert("Chitarra", "")
        
        risultato = WordDAOMySQL.select_all()
        self.assertEqual(len(risultato), 0)

    def test_insert_valori_validi_inserisce_record_correttamente(self):
        self._inserisci_categoria_helper("Città")
        
        WordDAOMySQL.insert("Roma", "Città")
        
        risultato = WordDAOMySQL.select_by_id("Roma", "Città")
        self.assertIsNotNone(risultato)
        self.assertEqual(risultato.token, "Roma")

    # Test per il metodo update_category

    def test_update_category_parametri_nulli_o_vuoti_nessuna_modifica(self):
        self._inserisci_categoria_helper("Sport")
        self._inserisci_categoria_helper("Hobby")
        WordDAOMySQL.insert("Calcio", "Sport")
        
        WordDAOMySQL.update_category(None, "Sport", "Hobby")
        WordDAOMySQL.update_category("Calcio", None, "Hobby")
        WordDAOMySQL.update_category("", "Sport", "Hobby")
        WordDAOMySQL.update_category("Calcio", "", "Hobby")
        
        invariato = WordDAOMySQL.select_by_id("Calcio", "Sport")
        self.assertIsNotNone(invariato)
        self.assertEqual(invariato.category, "Sport")

    def test_update_category_valori_validi_aggiorna_record_correttamente(self):
        self._inserisci_categoria_helper("Frutta")
        self._inserisci_categoria_helper("Cibo")
        WordDAOMySQL.insert("Mela", "Frutta")
        
        WordDAOMySQL.update_category("Mela", "Frutta", "Cibo")
        
        vecchio_record = WordDAOMySQL.select_by_id("Mela", "Frutta")
        nuovo_record = WordDAOMySQL.select_by_id("Mela", "Cibo")
        
        self.assertIsNone(vecchio_record)
        self.assertIsNotNone(nuovo_record)
        self.assertEqual(nuovo_record.category, "Cibo")

    # Test per il metodo delete

    def test_delete_parametri_nulli_o_vuoti_nessuna_cancellazione(self):
        self._inserisci_categoria_helper("Pianeti")
        WordDAOMySQL.insert("Marte", "Pianeti")
        
        WordDAOMySQL.delete(None, "Pianeti")
        WordDAOMySQL.delete("Marte", None)
        WordDAOMySQL.delete("", "Pianeti")
        WordDAOMySQL.delete("Marte", "")
        
        record = WordDAOMySQL.select_by_id("Marte", "Pianeti")
        self.assertIsNotNone(record)

    def test_delete_valori_validi_rimuove_record_correttamente(self):
        self._inserisci_categoria_helper("Mestieri")
        WordDAOMySQL.insert("Avvocato", "Mestieri")
        
        WordDAOMySQL.delete("Avvocato", "Mestieri")
        
        record = WordDAOMySQL.select_by_id("Avvocato", "Mestieri")
        self.assertIsNone(record)

if __name__ == '__main__':
    unittest.main()