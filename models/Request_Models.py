from pydantic import BaseModel,field_validator
from typing import List

class LoginReq(BaseModel):
    username : str
    password : str

    @field_validator('username')
    @classmethod
    def username_valid(cls,value : str):
        if value == "":
            raise ValueError('Username is empty..')
        elif value.lower().endswith('@gmail.com'):
            pass
        else:
            raise ValueError('The Username is not gmail address..')
        return value
    
    @field_validator('password')
    @classmethod
    def password_valid(cls,value : str):
        if value == "":
            raise ValueError('Password is Empty..')
        return value
    




class ProductReq(BaseModel):
    product_id : int
    qty : int

    @field_validator('product_id','qty')
    @classmethod
    def checking_valid(cls,value : int):
        if value <= 0:
            raise ValueError('Invalid Product ID or QTY')
        return value



class CreateOrderReq(BaseModel):
    products : List[ProductReq]
    
    @field_validator('products')
    @classmethod
    def check_prod(cls,value : List):
        if len(value) == 0:
            raise ValueError('Empty Products List')
        return value



class ProductAddModel(BaseModel):
    name : str
    price : float
    stock : int

    @field_validator('name')
    @classmethod
    def checking_valid(cls,value : int):
        if value == '':
            raise ValueError('Empty Name')
        return value
    
    @field_validator('price','stock')
    @classmethod
    def checking_valid(cls,value : int):
        if value <= 0:
            raise ValueError('Negative Value not allowed')
        return value


