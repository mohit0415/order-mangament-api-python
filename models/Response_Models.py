from pydantic import BaseModel
from datetime import datetime
from typing import List

class Order_Creation_Model(BaseModel):
    message : str
    order_id : int
    total_amount : float

class Order_Get(BaseModel):
    order_id : int
    total_amt : float
    status : str
    created_at : datetime

class List_Of_Orders(BaseModel):
    order_by_user : List[Order_Get]