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
        
        with DBManagerMySQL.getConnection() as conn:
            with conn.cursor() as cursor:
                # Tabelle
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS category (
                        name                    VARCHAR(50),
                        totalSubcategories      INTEGER DEFAULT 0,
                        totalWords              INTEGER DEFAULT 0,
                        supercategory           VARCHAR(50),
                        
                        PRIMARY KEY(name),
                        FOREIGN KEY(supercategory) REFERENCES category(name)
                            ON DELETE SET NULL
                            ON UPDATE CASCADE
                    )
                """)
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS word (
                        token                   VARCHAR(50),
                        category                VARCHAR(50),
                        
                        PRIMARY KEY(token, category),
                        FOREIGN KEY(category) REFERENCES category(name)
                            ON DELETE CASCADE
                            ON UPDATE CASCADE
                    )
                """)

                # Trigger
                cursor.execute("""
                    CREATE TRIGGER IF NOT EXISTS updateTotalSubcategoriesOnInsert
                    AFTER INSERT ON category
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
                    CREATE TRIGGER IF NOT EXISTS updateTotalSubcategoriesOnDelete
                    AFTER DELETE ON category
                    FOR EACH ROW
                    BEGIN
                        UPDATE category
                        SET totalSubcategories = totalSubcategories- 1
                        WHERE name = OLD.supercategory;
                    END
                """)
                cursor.execute("""
                    CREATE TRIGGER IF NOT EXISTS updateTotalWordsOnInsert
                    AFTER INSERT ON word
                    FOR EACH ROW
                    BEGIN
                        UPDATE category
                        SET totalWords = totalWords + 1
                        WHERE name = NEW.category;
                    END
                """)
                cursor.execute("""
                    CREATE TRIGGER IF NOT EXISTS updateTotalWordsOnDelete
                    AFTER DELETE ON word
                    FOR EACH ROW
                    BEGIN
                        UPDATE category
                        SET totalWords = totalWords- 1
                        WHERE name = OLD.category;
                    END
                """)

            conn.commit()
        
