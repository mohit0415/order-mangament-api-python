from sqlalchemy.ext.declarative import declarative_base 
from sqlalchemy import Column,Integer,String,Float,DateTime,ForeignKey
from datetime import datetime

Base = declarative_base()


class Users(Base):

    __tablename__ = 'users'

    id = Column(Integer,primary_key=True,autoincrement=True,index=True)
    role = Column(String(100),nullable=False)
    name= Column(String(100),nullable=False)
    email = Column(String(100),nullable=False)
    password = Column(String(100),nullable=False)
    created_at = Column(DateTime,nullable=False,default=datetime.now)

class Products(Base):

    __tablename__ = 'products'

    id = Column(Integer,primary_key=True,autoincrement=True,index=True)
    name = Column(String(100),nullable=False)
    price = Column(Float,nullable=False)
    stock = Column(Integer,nullable=False)
    created_at = Column(DateTime,nullable=False,default=datetime.now)

class Orders(Base):
    __tablename__ = 'orders'
    
    id = Column(Integer,primary_key=True,autoincrement=True,index=True)
    user_id = Column(Integer,ForeignKey('users.id'),nullable=False)
    total_amt = Column(Float,nullable=False)
    status = Column(String(100),nullable=False)
    created_at = Column(DateTime,nullable=False,default=datetime.now)


class Order_Items(Base):

    __tablename__ = 'order_items'

    id = Column(Integer,primary_key=True,autoincrement=True,index=True)
    order_id = Column(Integer,ForeignKey('orders.id'),nullable=False)
    product_id = Column(Integer,ForeignKey('products.id'),nullable=False)
    qty = Column(Integer,nullable=False)
    price = Column(Float,nullable=False)






    




