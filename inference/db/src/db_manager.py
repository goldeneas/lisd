import mysql.connector

class DBManagerMySQL:

    @staticmethod
    def getConnection():
        return mysql.connector.connect(
            host="localhost",
            user="www",
            password="www",
            database="lisdDB"
        )
    
    @staticmethod
    def initDatabase() -> None:

        print("[INFO] Avvio configurazione iniziale come root...")
        
        # Connessione tramite Unix Socket per bypassare i blocchi di rete di Ubuntu.
        # Questo equivale a digitare 'sudo mysql' nel terminale.

        # Per Windows: Rimossa la connessione tramite Unix Socket (/var/run/...) 
        # e configurata la connessione TCP standard per Windows.
        try:
            root_conn = mysql.connector.connect(
                #unix_socket="/var/run/mysqld/mysqld.sock",
                host="localhost",
                user="root",
                password=""
            )
        except mysql.connector.Error as err:
            # print("\n[ERRORE CRITICO] Impossibile connettersi come root tramite Unix Socket.")
            # print("ASSICURATI di lanciare i test anteponendo 'sudo' al comando Python!")
            print("\n[ERRORE CRITICO] Impossibile connettersi come root.")
            print("Assicurati che il servizio MySQL sia avviato su Windows!")
            raise err

        # Esecuzione dei comandi di configurazione iniziale (quelli fatti prima da CLI)
        with root_conn:
            with root_conn.cursor() as cursor:
                print("[INFO] Creazione database e utente 'www'...")
                cursor.execute("CREATE DATABASE IF NOT EXISTS lisdDB;")
                cursor.execute("CREATE USER IF NOT EXISTS 'www'@'localhost' IDENTIFIED BY 'www';")
                cursor.execute("GRANT ALL PRIVILEGES ON lisdDB.* TO 'www'@'localhost';")
                # cursor.execute("ALTER USER 'www'@'localhost' IDENTIFIED WITH mysql_native_password BY 'www';")
                # cursor.execute("FLUSH PRIVILEGES;")
                
                print("[INFO] Sblocco dei permessi per la creazione di Trigger/Procedure...")
                cursor.execute("SET GLOBAL log_bin_trust_function_creators = 1;")
                
            root_conn.commit()
        print("[INFO] Configurazione ambiente root completata con successo.")

        # Connessione standard con l'utente 'www' appena creato per generare la struttura
        print("[INFO] Creazione delle tabelle e dei trigger nel database lisdDB...")
        with DBManagerMySQL.getConnection() as conn:
            with conn.cursor() as cursor:
                # Tabelle
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS category (
                        name                    VARCHAR(50),
                        totalSubcategories      INTEGER DEFAULT 0,
                        totalWords              INTEGER DEFAULT 0,
                        
                        PRIMARY KEY(name)
                    )
                """)
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS hierarchy (
                        subcategory             VARCHAR(50),
                        supercategory           VARCHAR(50),
                               
                        PRIMARY KEY(subcategory),
                        FOREIGN KEY(subcategory) REFERENCES category(name)
                            ON DELETE RESTRICT
                            ON UPDATE CASCADE,
                        FOREIGN KEY(supercategory) REFERENCES category(name)
                            ON DELETE RESTRICT
                            ON UPDATE CASCADE
                    )
                """)
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS word (
                        token                   VARCHAR(50),
                        category                VARCHAR(50) NOT NULL,
                        
                        PRIMARY KEY(token, category),
                        FOREIGN KEY(category) REFERENCES category(name)
                            ON DELETE RESTRICT
                            ON UPDATE CASCADE
                    )
                """)

                # Trigger
                cursor.execute("""
                    CREATE TRIGGER IF NOT EXISTS updateTotalSubcategoriesOnInsert
                    BEFORE INSERT ON hierarchy
                    FOR EACH ROW
                    BEGIN
                        IF NEW.supercategory IS NOT NULL THEN
                            UPDATE category
                            SET totalSubcategories = totalSubcategories + 1
                            WHERE name = NEW.supercategory;
                        END IF;
                    END
                """)
                cursor.execute("""
                    CREATE TRIGGER IF NOT EXISTS updateTotalSubcategoriesOnUpdate
                    BEFORE UPDATE ON hierarchy
                    FOR EACH ROW
                    BEGIN
                        IF NOT (NEW.supercategory <=> OLD.supercategory) THEN
                            IF OLD.supercategory IS NOT NULL THEN
                                UPDATE category
                                SET totalSubcategories = totalSubcategories- 1
                                WHERE name = OLD.supercategory;
                            END IF;
                            IF NEW.supercategory IS NOT NULL THEN
                                UPDATE category
                                SET totalSubcategories = totalSubcategories + 1
                                WHERE name = NEW.supercategory;
                            END IF;
                        END IF;
                    END
                """)
                cursor.execute("""
                    CREATE TRIGGER IF NOT EXISTS updateTotalSubcategoriesOnDelete 
                    BEFORE DELETE ON hierarchy
                    FOR EACH ROW
                    BEGIN
                        IF OLD.supercategory IS NOT NULL THEN
                            UPDATE category
                            SET totalSubcategories = totalSubcategories - 1
                            WHERE name = OLD.supercategory;
                        END IF;
                    END
                """)
                cursor.execute("""
                    CREATE PROCEDURE IF NOT EXISTS deleteCategory(IN oldname VARCHAR(50))
                    BEGIN
                        DECLARE tmpSupercategory VARCHAR(50);
                        
                        SELECT supercategory INTO tmpSupercategory
                        FROM hierarchy 
                        WHERE subcategory = oldname;  

                        UPDATE hierarchy
                        SET supercategory = tmpSupercategory
                        WHERE supercategory = oldname;

                        DELETE FROM hierarchy 
                        WHERE subcategory = oldname;

                        IF tmpSupercategory IS NULL THEN 
                            DELETE FROM word
                            WHERE category = oldname;
                        ELSE 
                            DELETE old FROM word old JOIN word parent ON old.token = parent.token
                            WHERE parent.category = tmpSupercategory 
                            AND old.category = oldname;

                            UPDATE word
                            SET category = tmpSupercategory
                            WHERE category = oldname;
                        END IF;

                        DELETE FROM category 
                        WHERE name = oldname;
                    END
                """)
                cursor.execute("""
                    CREATE TRIGGER IF NOT EXISTS updateTotalWordsOnInsert 
                    BEFORE INSERT ON word
                    FOR EACH ROW
                    BEGIN
                        UPDATE category
                        SET totalWords = totalWords + 1
                        WHERE name = NEW.category;
                    END
                """)
                cursor.execute("""
                    CREATE TRIGGER IF NOT EXISTS updateTotalWordsOnUpdate
                    BEFORE UPDATE ON word
                    FOR EACH ROW
                    BEGIN
                        UPDATE category
                        SET totalWords = totalWords - 1
                        WHERE name = OLD.category;
                        
                        UPDATE category
                        SET totalWords = totalWords + 1
                        WHERE name = NEW.category;
                    END
                """)
                cursor.execute("""
                    CREATE TRIGGER IF NOT EXISTS updateTotalWordsOnDelete
                    BEFORE DELETE ON word
                    FOR EACH ROW
                    BEGIN
                        UPDATE category
                        SET totalWords = totalWords - 1
                        WHERE name = OLD.category;
                    END
                """)

            conn.commit()
        print("[SUCCESS] Database inizializzato e pronto per i test!")
        
