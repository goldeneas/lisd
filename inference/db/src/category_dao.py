from abc import ABC, abstractmethod
from dataclasses import dataclass
import mysql.connector
from db.src.db_manager import DBManagerMySQL

# Model
@dataclass
class Category:
    name: str
    totalSubcategories: int
    totalWords: int 
    supercategory: str | None

@dataclass
class Hierarchy:
    subcategory: str
    supercategory: str | None


# Data Access Object (DAO) Interface
class CategoryDAO(ABC):
    @abstractmethod
    def select_by_id(self, name: str) -> Category | None:
        pass

    @abstractmethod
    def select_all(self) -> list[Category]:
        pass

    @abstractmethod
    def get_total_words_from_root(self, name: str) -> int:
        pass

    @abstractmethod
    def insert(self, name: str, supercategory: str | None) -> None:
        pass

    @abstractmethod
    def update_supercategory(self, name: str, newSupercategory: str | None) -> None:
        pass

    @abstractmethod
    def delete(self, name: str) -> None:
        pass


# MySQL Concrete DAO
class CategoryDAOMySQL(CategoryDAO):

    def select_by_id(self, name: str) -> Category | None:
        if not name:
            return None

        name = name.lower()

        res = None

        with DBManagerMySQL.getConnection() as conn:
            with conn.cursor(dictionary=True) as cursor:
                cursor.execute(""" 
                    SELECT category.*, hierarchy.supercategory
                    FROM category JOIN hierarchy ON category.name = hierarchy.subcategory
                    WHERE category.name = %s
                """, (name,))
                
                row = cursor.fetchone()
                if row:
                    res = Category(
                        name=row["name"], 
                        totalSubcategories=row["totalSubcategories"], 
                        totalWords=row["totalWords"], 
                        supercategory=row["supercategory"]
                    )
        return res        


    def select_all(self) -> list[Category]:
        
        result: list[Category] = []

        with DBManagerMySQL.getConnection() as conn:
            with conn.cursor(dictionary=True) as cursor:
                cursor.execute("""
                    SELECT category.*, hierarchy.supercategory
                    FROM category JOIN hierarchy ON category.name = hierarchy.subcategory
                """)

                for row in cursor:
                    result.append(Category(
                        name=row["name"], 
                        totalSubcategories=row["totalSubcategories"], 
                        totalWords=row["totalWords"], 
                        supercategory=row["supercategory"]
                    ))
        return result
        
    def get_total_words_from_root(self, name: str) -> int:
        if not name:
            return 0

        name = name.lower()

        res: int = 0

        with DBManagerMySQL.getConnection() as conn:
            with conn.cursor(dictionary=True) as cursor:
                # Una query ricorsiva è realizzata pensando al paradigma del dividet et impera:
                # - un passo base
                # - un passo ricorsivo
                # In questo caso il passo base è selezionare la radice.
                # Il passo ricorsivo è invece selezionare tutte le sottocategorie per una certa categoria.
                # Questo ovviamente lo si realizza con un join in quanto possiamo dire che generalmente
                # correla dati contenuti in relazioni diverse.
                # 
                # Nel caso in cui ho che name è non esiste, allora la query ricorsiva mi ritornerà NULL.
                # Per arginare questo, utilizzo la funzione COALESCE che mi permette di restituire un
                # valore di fallback nel caso ciò che la query ritorna è NULL

                cursor.execute("""
                    WITH RECURSIVE rs AS (
                        SELECT name, totalWords
                        FROM category
                        WHERE name = %s

                        UNION ALL

                        SELECT c.name, c.totalWords
                        FROM category c 
                        JOIN hierarchy h ON c.name = h.subcategory
                        JOIN rs ON h.supercategory = rs.name
                    ) 
                    SELECT COALESCE(SUM(totalWords),0) AS total FROM rs
                """, (name, ))

                row = cursor.fetchone()
                if row:
                    res = int(row["total"])
        return res

    def insert(self, name: str, supercategory: str | None) -> None:
        if not name:
            return

        name = name.lower()
        if supercategory:
            supercategory = supercategory.lower()
        else: # Previene crash se viene passata la stringa ""
            supercategory = None

        with DBManagerMySQL.getConnection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(""" 
                    INSERT INTO category (name)
                    VALUES (%s)
                """, (name, ))
                cursor.execute("""
                    INSERT INTO hierarchy (subcategory, supercategory)
                    VALUES (%s, %s)
                """, (name, supercategory))

            conn.commit()

    
    def update_supercategory(self, name: str, newSupercategory: str | None) -> None:
        if not name:
            return

        name = name.lower()
        if newSupercategory:
            newSupercategory = newSupercategory.lower()
        else: # Previene crash se viene passata la stringa ""
            newSupercategory = None

        with DBManagerMySQL.getConnection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("""
                    UPDATE hierarchy
                    SET supercategory = %s
                    WHERE subcategory = %s
                """, (newSupercategory, name))

            conn.commit()

    def delete(self, name: str) -> None:
        if not name:
            return 
        
        name = name.lower()

        with DBManagerMySQL.getConnection() as conn:
            with conn.cursor() as cursor:
                cursor.callproc('deleteCategory', [name])

            conn.commit()   
        