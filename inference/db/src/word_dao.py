from abc import ABC, abstractmethod
from dataclasses import dataclass
import mysql.connector
from db.src.db_manager import DBManagerMySQL

# Model
@dataclass
class Word:
    token: str
    category: str


# Data Access Object (DAO) Interface
class WordDAO(ABC):
    @abstractmethod
    def select_by_id(self, token: str, category: str) -> Word | None:
        pass

    @abstractmethod
    def select_all(self) -> list[Word]:
        pass

    @abstractmethod
    def select_all_of_token(self, token: str) -> list[Word]:
        pass

    @abstractmethod
    def select_all_of_category(self, category: str) -> list[Word]:
        pass

    @abstractmethod
    def insert(self, token: str, category: str) -> None:
        pass

    @abstractmethod
    def update_category(self, token: str, oldCategory: str, newCategory: str) -> None:
        pass

    @abstractmethod
    def delete(self, token: str, category: str) -> None:
        pass


# MySQL Concrete DAO
class WordDAOMySQL(WordDAO):

    def select_by_id(self, token: str, category: str) -> Word | None:
        if not token or not category:
            return None
        
        token = token.lower()
        category = category.lower()
        
        with DBManagerMySQL.getConnection() as conn:
            with conn.cursor(dictionary=True) as cursor:
                cursor.execute(""" 
                    SELECT *
                    FROM word
                    WHERE token = %s AND category = %s 
                """, (token, category))
                
                row = cursor.fetchone()
                if row:
                    return Word(
                        token=row["token"], 
                        category=row["category"]
                    )
                return None

    def select_all(self) -> list[Word]:
        
        with DBManagerMySQL.getConnection() as conn:
            with conn.cursor(dictionary=True) as cursor:
                cursor.execute("""
                    SELECT *
                    FROM word
                """)

                result: list[Word] = []
                for row in cursor:
                    result.append(Word(
                        token=row["token"], 
                        category=row["category"]
                    ))
                return result
        

    def select_all_of_token(self, token: str) -> list[Word]:
        if not token:
            return []
        
        token = token.lower()

        with DBManagerMySQL.getConnection() as conn:
            with conn.cursor(dictionary=True) as cursor:
                cursor.execute("""
                    SELECT category
                    FROM word
                    WHERE token = %s
                """, (token,))

                result: list[Word] = []
                for row in cursor:
                    result.append(Word(
                        token=token,
                        category=row["category"]
                    ))
                return result
            

    def select_all_of_category(self, category) -> list[Word]:
        if not category:
            return []
        
        category = category.lower()

        with DBManagerMySQL.getConnection() as conn:
            with conn.cursor(dictionary=True) as cursor:
                cursor.execute("""
                    SELECT token
                    FROM word
                    WHERE category = %s
                """, (category,))

                result: list[Word] = []
                for row in cursor:
                    result.append(Word(
                        token=row["token"],
                        category=category
                    ))
                return result
        
    def insert(self, token: str, category: str) -> None:
        if not token or not category:
            return
        
        token = token.lower()
        category = category.lower()
        
        with DBManagerMySQL.getConnection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO word (token, category)
                    VALUES (%s, %s)
                """, (token, category))

            conn.commit()

    def update_category(self, token: str, oldCategory: str, newCategory: str) -> None:
        if not token or not oldCategory or not newCategory:
            return
        
        token = token.lower()
        oldCategory = oldCategory.lower()
        newCategory = newCategory.lower()
        
        with DBManagerMySQL.getConnection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("""
                    UPDATE word
                    SET category = %s
                    WHERE token = %s AND category = %s
                """, (newCategory, token, oldCategory))

            conn.commit()
    

    def delete(self, token: str, category: str) -> None:
        if not token or not category:
            return 
        
        token = token.lower()
        category = category.lower()
        
        with DBManagerMySQL.getConnection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("""
                    DELETE FROM word
                    WHERE token = %s AND category = %s
                """, (token, category))

            conn.commit()
    