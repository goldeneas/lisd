from abc import ABC, abstractmethod
from dataclasses import dataclass
import mysql.connector
from inference.db.src.db_manager import DBManagerMySQL

# Model
@dataclass
class Word:
    token: str
    category: str


# Data Access Object (DAO) Interface
class WordDAO(ABC):
    @abstractmethod
    def select_by_id(token: str, category: str) -> Word | None:
        pass

    @abstractmethod
    def select_all() -> list[Word]:
        pass

    @abstractmethod
    def select_all_of_category(category: str) -> list[Word]:
        pass

    @abstractmethod
    def insert(token: str, category: str) -> None:
        pass

    @abstractmethod
    def update_category(token: str, oldCategory: str, newCategory: str) -> None:
        pass

    @abstractmethod
    def delete(token: str, category: str) -> None:
        pass


# MySQL Concrete DAO
class WordDAOMySQL(WordDAO):

    def select_by_id(token: str, category: str) -> Word | None:
        if not token or not category:
            return None
        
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

    def select_all() -> list[Word]:
        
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
        
    def select_all_of_category(category) -> list[Word]:
        if not category:
            return []
        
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
        
    def insert(token: str, category: str) -> None:
        if not token or not category:
            return
        
        with DBManagerMySQL.getConnection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO word (token, category)
                    VALUES (%s, %s)
                """, (token, category))

            conn.commit()

    def update_category(token: str, category: str, newCategory: str) -> None:
        if not token or not category:
            return
        
        with DBManagerMySQL.getConnection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("""
                    UPDATE word
                    SET category = %s
                    WHERE token = %s AND category = %s
                """, (newCategory, token, category))

            conn.commit()
    

    def delete(token: str, category: str) -> None:
        if not token or not category:
            return 
        
        with DBManagerMySQL.getConnection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("""
                    DELETE FROM word
                    WHERE token = %s AND category = %s
                """, (token, category))

            conn.commit()
    