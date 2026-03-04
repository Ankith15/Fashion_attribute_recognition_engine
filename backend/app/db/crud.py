from sqlalchemy.orm import Session
from models. fashion_item import FashionItem
from schemas.fashion_item import FashionItemCreate

def create_fashion_item(db:Session, item_in: FashionItemCreate) -> FashionItem:
    db_item = FashionItem(**item_in.model_dump())
    # staging the object like git add .
    db.add(db_item)

    # commit the transaction (like permeanently write it in PostgreSQL)
    db.commit()

    # refresh the object to get the db generated fields( like id and created at)
    db.refresh(db_item)

    return db_item

def get_all_fashion_item(db:Session, skip:int=0, limit: int=100):

    return db.query(FashionItem).offset(skip).limit(limit).all()
