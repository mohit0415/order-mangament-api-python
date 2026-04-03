from fastapi import APIRouter,Depends
from db import database_models
from db.database_config import db_engine
from models.Request_Models import LoginReq,ProductAddModel
from helpers.db_helper import db_help
from sqlalchemy.orm import Session
from services.order_services import loginservice,verify_token,admin_verify,user_verify
from fastapi import Request
from limiters.limiter import limiter
from services import order_services
from models.Request_Models import CreateOrderReq

router = APIRouter()

database_models.Base.metadata.create_all(bind=db_engine)



@router.post('/login')
@limiter.limit('5/minute')
def loginVerify(request : Request ,loginData : LoginReq,db : Session = Depends(db_help)):
    """Authenticate user and return JWT token.

    - **loginData**: LoginReq model containing username and password
    - **returns**: JSON with token on successful authentication
    """
    order_services.logger.info('Endpoint /login called')
    return loginservice(loginData=loginData,db=db)

@router.get('/protected')
@limiter.limit('10/minute')
def protectedRouteExample(request : Request ,user : dict = Depends(verify_token)):
    """Example protected route that verifies token and returns greeting.

    - **user**: token payload returned by verify_token
    """
    order_services.logger.info('Endpoint /protected called')
    return {
        "detail":f" Hello {user['sub']}"
    }


#-------------USER----------------------------------
@router.post('/makeOrderUser')
@limiter.limit('10/minute')
def create_order(request : Request,ordReq : CreateOrderReq, user : dict = Depends(user_verify), db : Session = Depends(db_help)):
    """Create an order for authenticated user.

    - **ordReq**: CreateOrderReq containing product list and quantities
    - **user**: authenticated user from token
    """
    order_services.logger.info('Endpoint /makeOrderUser called')
    return order_services.create_order_user(orderReq=ordReq,db=db,user=user)

@router.get('/getOrdDetailUser/{order_id}')
@limiter.limit('10/minute')
def get_order_details_user(request : Request,order_id :int,db : Session =Depends(db_help),user : dict =Depends(user_verify)):
    """Get details for a specific order belonging to authenticated user.

    - **order_id**: ID of the order to fetch
    """
    order_services.logger.info(f'Endpoint /getOrdDetailUser/{order_id} called')
    return order_services.get_order_details(order_id=order_id,db=db,user=user)


@router.get('/getOrderUser')
@limiter.limit('10/minute')
def get_order_user(request : Request,db : Session =Depends(db_help),user : dict  =Depends(user_verify)):
    """Get list of orders for authenticated user.
    """
    order_services.logger.info('Endpoint /getOrderUser called')
    return order_services.get_order(db=db,user=user)


@router.get('/cancelOrdUser/{order_id}')
@limiter.limit('10/minute')
def cancel_ord_user(request : Request,order_id :int,db : Session = Depends(db_help),user : dict = Depends(user_verify)):
    """Cancel an order for authenticated user if allowed.

    - **order_id**: ID of the order to cancel
    """
    order_services.logger.info(f'Endpoint /cancelOrdUser/{order_id} called')
    return order_services.cancel_order(db=db,order_id=order_id,user=user)

#------------------ADMIN---------------------------


@router.get('/viewOrdAdmin')
@limiter.limit('10/minute')
def get_and_view_order_admin(request : Request,db : Session = Depends(db_help),user : dict = Depends(admin_verify)):
    """Admin: view all orders in the system.
    """
    order_services.logger.info('Endpoint /viewOrdAdmin called')
    return order_services.get_and_view_order(db=db,user=user)



@router.get('/viewPerOrdAdmin/{ord_id}')
@limiter.limit('10/minute')
def get_order_admin(request : Request,ord_id :int ,db : Session = Depends(db_help),user : dict = Depends(admin_verify)):
    """Admin: get a specific order by id.

    - **ord_id**: ID of the order to fetch
    """
    order_services.logger.info(f'Endpoint /viewPerOrdAdmin/{ord_id} called')
    return order_services.get_order_admin(db=db,order_id=ord_id,user=user)


@router.get('/confirmAdmin/{order_id}')
@limiter.limit('10/minute')
def confirm_order(request: Request,order_id: int, db: Session =Depends(db_help), user: dict = Depends(admin_verify)):
    """Admin: confirm an order (moves status to CONFIRMED).

    - **order_id**: ID of the order to confirm
    """
    order_services.logger.info(f'Endpoint /confirmAdmin/{order_id} called')
    return order_services.confirm_order(order_id=order_id,db=db,user=user)


@router.get('/shipAdmin/{order_id}')
@limiter.limit('10/minute')
def ship_order(request : Request,order_id: int, db: Session = Depends(db_help), user: dict = Depends(admin_verify)):
    """Admin: mark an order as SHIPPED.

    - **order_id**: ID of the order to ship
    """
    order_services.logger.info(f'Endpoint /shipAdmin/{order_id} called')
    return order_services.ship_order(order_id=order_id,db=db,user=user)


@router.get('/delAdmin/{order_id}')
@limiter.limit('10/minute')
def deliver_order(request : Request,order_id: int, db: Session =Depends(db_help), user: dict = Depends(admin_verify)):
    """Admin: mark an order as DELIVERED.

    - **order_id**: ID of the order to mark delivered
    """
    order_services.logger.info(f'Endpoint /delAdmin/{order_id} called')
    return order_services.deliver_order(order_id=order_id,db=db,user=user)


@router.get('/cancelOrdAdmin/{order_id}')
@limiter.limit('10/minute')
def admin_cancel_order(request : Request,order_id: int, db: Session = Depends(db_help), user: dict = Depends(admin_verify)):
    """Admin: cancel an order and restore stock if applicable.

    - **order_id**: ID of the order to cancel
    """
    order_services.logger.info(f'Endpoint /cancelOrdAdmin/{order_id} called')
    return order_services.admin_cancel_order(order_id=order_id,db=db,user=user)


@router.post('/addPrdAdmin')
@limiter.limit('10/minute')
def add_product(request : Request,productReq: ProductAddModel, db: Session = Depends(db_help), user: dict = Depends(admin_verify)):
    """Admin: add a new product to inventory.

    - **productReq**: ProductAddModel with name, price and stock
    """
    order_services.logger.info('Endpoint /addPrdAdmin called')
    return order_services.add_product(db=db,productReq=productReq,user=user)