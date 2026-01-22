from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv
import os
import json

from models import create_tables, Book, Publisher, Shop, Stock, Sale


load_dotenv(dotenv_path=".env")
host = os.getenv("DB_HOST")
port = os.getenv("DB_PORT")
user = os.getenv("DB_USER")
password = os.getenv("DB_PASSWORD")
db_name = os.getenv("DB_NAME")
DSN = f"postgresql://{user}:{password}@{host}:{port}/{db_name}"


if __name__ == "__main__":
    engine = create_engine(DSN)
    create_tables(engine)
    Session = sessionmaker(autocommit=False, bind=engine)

    with open("tests_data.json", "r") as f:
        data = f.read()
        books_list = json.loads(data)
        print("Data loaded")

    with Session() as session:
        for book in books_list:
            model_class = {
                "book": Book,
                "publisher": Publisher,
                "shop": Shop,
                "stock": Stock,
                "sale": Sale,
            }[book.get("model")]
            data = model_class(id=book.get("pk"), **book.get("fields"))
            session.add(data)
        session.commit()
        print("Data added")

    inp = int(input("Enter publisher id: "))
    with Session() as session:
        query = (
            session.query(Book.title, Shop.name, Sale.price, Sale.date_sale)
            .join(Publisher, Book.id_publisher == Publisher.id)
            .join(Stock, Book.id == Stock.id_book)
            .join(Shop, Stock.id_shop == Shop.id)
            .join(Sale, Stock.id == Sale.id_stock)
            .filter(Publisher.id == inp)
            .order_by(Book.title, Shop.name, Sale.date_sale)
        )

        results = query.all()
        for row in results:
            print(row)
