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
        
