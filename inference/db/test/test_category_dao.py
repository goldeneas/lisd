import unittest
from inference.db.src.category_dao import CategoryDAOMySQL
from inference.db.src.db_manager import DBManagerMySQL

class CategoryDAOTest(unittest.TestCase):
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

    # Test per il metodo select_by_id

    def test_select_by_id_nome_nullo_o_vuoto_ritorna_none(self):
        risultato_none = CategoryDAOMySQL.select_by_id(None)
        risultato_vuoto = CategoryDAOMySQL.select_by_id("")
        
        self.assertIsNone(risultato_none)
        self.assertIsNone(risultato_vuoto)

    def test_select_by_id_record_esistente_ritorna_category(self):
        CategoryDAOMySQL.insert("Elettronica", None)
        
        categoria = CategoryDAOMySQL.select_by_id("Elettronica")
        
        self.assertIsNotNone(categoria)
        self.assertEqual(categoria.name, "Elettronica")
        self.assertIsNone(categoria.supercategory)

    def test_select_by_id_record_inesistente_ritorna_none(self):
        risultato = CategoryDAOMySQL.select_by_id("Inesistente")
        
        self.assertIsNone(risultato)

    # Test per il metodo select_all

    def test_select_all_db_vuoto_ritorna_lista_vuota(self):
        risultato = CategoryDAOMySQL.select_all()
        
        self.assertEqual(len(risultato), 0)

    def test_select_all_db_popolato_ritorna_lista_completa(self):
        CategoryDAOMySQL.insert("A", None)
        CategoryDAOMySQL.insert("B", "A")
        
        risultato = CategoryDAOMySQL.select_all()
        
        self.assertEqual(len(risultato), 2)

    # Test per il metodo get_total_words_from_root

    def test_get_total_words_from_root_nome_nullo_o_vuoto_ritorna_zero(self):
        risultato_none = CategoryDAOMySQL.get_total_words_from_root(None)
        risultato_vuoto = CategoryDAOMySQL.get_total_words_from_root("")
        
        self.assertEqual(risultato_none, 0)
        self.assertEqual(risultato_vuoto, 0)

    def test_get_total_words_from_root_categoria_inesistente_ritorna_zero(self):
        risultato = CategoryDAOMySQL.get_total_words_from_root("Inesistente")
        
        self.assertEqual(risultato, 0)

    def test_get_total_words_from_root_singola_categoria_ritorna_totale_corretto(self):
        CategoryDAOMySQL.insert("Libri", None)
        with DBManagerMySQL.getConnection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("INSERT INTO word (token, category) VALUES ('Romanzo', 'Libri'), ('Giallo', 'Libri')")
            conn.commit()
        
        totale = CategoryDAOMySQL.get_total_words_from_root("Libri")
        
        self.assertEqual(totale, 2)

    def test_get_total_words_from_root_albero_di_categorie_ritorna_somma_ricorsiva(self):
        CategoryDAOMySQL.insert("Informatica", None)
        CategoryDAOMySQL.insert("Hardware", "Informatica")
        CategoryDAOMySQL.insert("Software", "Informatica")
        
        with DBManagerMySQL.getConnection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("INSERT INTO word (token, category) VALUES ('PC', 'Hardware'), ('Mouse', 'Hardware')")
                cursor.execute("INSERT INTO word (token, category) VALUES ('OS', 'Software')")
            conn.commit()
        
        totale_informatica = CategoryDAOMySQL.get_total_words_from_root("Informatica")
        totale_hardware = CategoryDAOMySQL.get_total_words_from_root("Hardware")
        
        self.assertEqual(totale_informatica, 3)
        self.assertEqual(totale_hardware, 2)

    # Test per il metodo insert

    def test_insert_nome_nullo_nessun_inserimento_eseguito(self):
        CategoryDAOMySQL.insert(None, "Radice")
        CategoryDAOMySQL.insert("", "Radice")
        
        risultato = CategoryDAOMySQL.select_all()
        self.assertEqual(len(risultato), 0)

    def test_insert_radice_inserisce_record_con_supercategory_null(self):
        CategoryDAOMySQL.insert("Sport", None)
        
        categoria = CategoryDAOMySQL.select_by_id("Sport")
        self.assertIsNotNone(categoria)
        self.assertIsNone(categoria.supercategory)

    def test_insert_sottocategoria_inserisce_record_con_supercategory_valorizzato(self):
        CategoryDAOMySQL.insert("Veicoli", None)
        CategoryDAOMySQL.insert("Auto", "Veicoli")
        
        categoria = CategoryDAOMySQL.select_by_id("Auto")
        self.assertIsNotNone(categoria)
        self.assertEqual(categoria.supercategory, "Veicoli")

    # Test per il metodo update_supercategory

    def test_update_supercategory_nome_nullo_nessuna_modifica_eseguita(self):
        CategoryDAOMySQL.insert("Mobili", None)
        
        CategoryDAOMySQL.update_supercategory(None, "Mobili")
        CategoryDAOMySQL.update_supercategory("", "Mobili")
        
        categoria = CategoryDAOMySQL.select_by_id("Mobili")
        self.assertIsNone(categoria.supercategory)

    def test_update_supercategory_valore_nuovo_aggiornato_correttamente(self):
        CategoryDAOMySQL.insert("Cibo", None)
        CategoryDAOMySQL.insert("Bevande", None)
        CategoryDAOMySQL.insert("Acqua", "Cibo")
        
        CategoryDAOMySQL.update_supercategory("Acqua", "Bevande")
        
        categoria = CategoryDAOMySQL.select_by_id("Acqua")
        self.assertEqual(categoria.supercategory, "Bevande")

    def test_update_supercategory_valore_none_rimuove_legame(self):
        CategoryDAOMySQL.insert("Animali", None)
        CategoryDAOMySQL.insert("Cani", "Animali")
        
        CategoryDAOMySQL.update_supercategory("Cani", None)
        
        categoria = CategoryDAOMySQL.select_by_id("Cani")
        self.assertIsNone(categoria.supercategory)

    # Test per il metodo delete

    def test_delete_nome_nullo_nessuna_cancellazione_eseguita(self):
        CategoryDAOMySQL.insert("Colori", None)
        
        CategoryDAOMySQL.delete(None)
        CategoryDAOMySQL.delete("")
        
        categoria = CategoryDAOMySQL.select_by_id("Colori")
        self.assertIsNotNone(categoria)

    def test_delete_categoria_esistente_rimuove_record_e_dipendenze(self):
        CategoryDAOMySQL.insert("Musica", None)
        
        CategoryDAOMySQL.delete("Musica")
        
        categoria = CategoryDAOMySQL.select_by_id("Musica")
        self.assertIsNone(categoria)


if __name__ == '__main__':
    unittest.main()