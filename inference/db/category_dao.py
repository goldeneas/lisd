from abc import ABC, abstractmethod
from dataclasses import dataclass
import mysql.connector
from inference.db.db_manager import DBManagerMySQL

# Model
@dataclass
class Category:
    name: str
    totalSubcategories: int
    totalWords: int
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

    # Le operazioni di update non sono contemplate

    @abstractmethod
    def delete(self, name: str) -> None:
        pass


# MySQL Concrete DAO
class CategoryDAOMySQL(CategoryDAO):

    def select_by_id(self, name: str) -> Category | None:
        if not name:
            return None

        with DBManagerMySQL.getConnection() as conn:
            with conn.cursor(dictionary=True) as cursor:
                cursor.execute(""" 
                    SELECT *
                    FROM category
                    WHERE name = %s
                """, (name,))
                
                row = cursor.fetchone()
                if row:
                    return Category(
                        name=row["name"], 
                        totalSubcategories=row["totalSubcategories"], 
                        totalWords=row["totalWords"], 
                        supercategory=row["supercategory"]
                    )
                return None

    def select_all(self) -> list[Category]:
        
        with DBManagerMySQL.getConnection() as conn:
            with conn.cursor(dictionary=True) as cursor:
                cursor.execute("""
                    SELECT *
                    FROM category
                """)

                result: list[Category] = []
                for row in cursor:
                    result.append(Category(
                        name=row["name"], 
                        totalSubcategories=row["totalSubcategories"], 
                        totalWords=row["totalWords"], 
                        supercategory=row["supercategory"]
                    ))
                return result
        
    def get_total_words_from_root(self, name) -> int:
        if not name:
            return 0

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
                        INNER JOIN rs ON c.supercategory = rs.name
                    ) 
                    SELECT COALESCE(SUM(totalWords),0) AS total FROM rs
                """, (name, ))

                row = cursor.fetchone()
                if row:
                    return int(row["total"])
                return 0

    def insert(self, name: str, supercategory: str | None) -> None:
        if not name:
            return
        
        with DBManagerMySQL.getConnection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(""" 
                    INSERT INTO category (name, supercategory)
                    VALUES (%s, %s)
                """, (name, supercategory))

            conn.commit()


    def delete(self, name: str) -> None:
        if not name:
            return 

        with DBManagerMySQL.getConnection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("""
                    DELETE FROM category
                    WHERE name = %s 
                """, (name,))

            conn.commit()   
        