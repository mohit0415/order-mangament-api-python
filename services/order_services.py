from models.Request_Models import LoginReq,CreateOrderReq,ProductReq,ProductAddModel
from sqlalchemy.orm import Session
from db.database_models import Users,Products,Order_Items,Orders
from fastapi import HTTPException,Depends
from fastapi.responses import JSONResponse
from jose import JWTError,jwt,ExpiredSignatureError
from fastapi.security import HTTPBearer,HTTPAuthorizationCredentials
from helpers.logger_config import setup_logger
from datetime import datetime
from models.Response_Models import Order_Creation_Model,Order_Get,List_Of_Orders
from datetime import datetime,timedelta

security = HTTPBearer()


SECRET_KEY = "mysecret"
ALGORITHM = "HS256"

logger = setup_logger()

#-----------------------------JWT TOKEN PART-------------------------------------
def loginservice(loginData : LoginReq,db : Session):
    """Authenticate user and return JWT token if credentials are valid."""
    logger.info(f"Login attempt for user: {loginData.username}")
    record = db.query(Users).filter(
        loginData.username == Users.email,
        loginData.password == Users.password,
        ).first()
    
    if record is None:
        logger.warning(f"Login failed for user: {loginData.username}")
        raise HTTPException(
            status_code=404,
            detail='Invalid Credntials..'
        )
    
    token = create_token_service(
        {
            "sub":loginData.username,
            "user_id":record.id,
            'role': record.role           
        }
        )
    logger.info(f"Login successful for user: {loginData.username}")
    return {
        "token" :  token
    }
    

def create_token_service(data : dict):
    """Create a JWT token with expiration."""
    logger.info(f"Creating JWT token for user: {data.get('sub')}")
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=6)
    to_encode.update({'exp' :expire})
    return jwt.encode(to_encode,SECRET_KEY,algorithm=ALGORITHM)

def verify_token(credentials : HTTPAuthorizationCredentials = Depends(security)):
    """Verify JWT token and return payload if valid."""
    token = credentials.credentials
    logger.info("Verifying JWT token.")
    try:
        payload= jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
            )
        logger.info("Token verified successfully.")
        return payload
    except ExpiredSignatureError:
        logger.warning("Token expired.")
        raise HTTPException(
            status_code=401,
            detail="Token expired"
        )
    except JWTError:
        logger.warning("Invalid token.")
        raise HTTPException(
            status_code=401,
            detail='Invalid Token'
        )

def user_verify(user : dict = Depends(verify_token)):
    """Dependency to verify user role is USER."""
    logger.info(f"User role check for USER: {user.get('role')}")
    if user.get('role') != 'USER':
        logger.warning("User is not authorized as USER.")
        raise HTTPException(status_code=403,detail='NOT USER,not authirized..') 
    return user


def admin_verify(user : dict = Depends(verify_token)):
    """Dependency to verify user role is ADMIN."""
    logger.info(f"User role check for ADMIN: {user.get('role')}")
    if user.get('role') != 'ADMIN':
        logger.warning("User is not authorized as ADMIN.")
        raise HTTPException(status_code=403,detail='NOT ADMIN,not authirized..')
    return user
    
#-----------------------------JWT TOKEN ENDING-------------------------------------

#-----------------------------------USER----------------------------------------------
def create_order_user(orderReq : CreateOrderReq,db : Session,user : dict):
    """Create an order for the authenticated user."""
    try:
        logger.info(f"User {user['user_id']} is creating an order.")
        users  = db.query(Users).filter(Users.id == user['user_id']).first()
        logger.info('USER VALIADTION STARTS')
        
        if not users:
            logger.info('USER NOT FOUND')
            raise HTTPException(
                status_code=404,
                detail='User not found'
            )
        
        total_amount = 0
        product_data = []

        for item in orderReq.products:
            logger.info(f"Checking product {item.product_id} for order.")
            product = db.query(Products).filter(Products.id == item.product_id)\
                                                                                .with_for_update()\
                                                                                .first()

            if not product:
                logger.warning(f"Product ID {item.product_id} not found.")
                raise HTTPException(
                status_code=404,
                detail=f'Product ID -{item.product_id} not found'
                )
            logger.info(f"Product {item.product_id} found.")
            if product.stock < item.qty:
                logger.warning(f"Insufficient stock for product {item.product_id}.")
                raise HTTPException(
                    status_code=400,
                    detail=f"Insufficient stock for product {item.product_id}"
                )
            
            sub_total = product.price * item.qty
            total_amount += sub_total

            product_data.append({
                "product": product,
                "qty": item.qty,
                "price": product.price
            })
            logger.info(f"Added product {item.product_id} to order data.")

        new_order = Orders(
            user_id=user["user_id"],
            total_amt=total_amount,
            status="PLACED",
            created_at=datetime.now()
        )

        logger.info('NEW ORDER INSTANCE CREATED')
        db.add(new_order)
        db.flush()
        logger.info(f"Order ID {new_order.id} created and added to DB (not committed yet)")

        for item in product_data:
            order_item =  Order_Items(
                order_id = new_order.id,
                product_id = item['product'].id,
                qty = item['qty'],
                price = item['price']
            )
            db.add(order_item)
            # Reduce stock
            item["product"].stock -= item["qty"]
            logger.info(f"Stock updated for product {item['product'].id} after placing order.")

        db.commit()
        logger.info(f"Order {new_order.id} saved to DB for user {user['user_id']}.")

        return Order_Creation_Model(
            message='Order seccessfully Created',
            order_id=new_order.id,
            total_amount=total_amount
        )
    except HTTPException as e:
        db.rollback()
        logger.warning(f"Order creation failed: {str(e)}")
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Unexpected error during order creation: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

def get_order(db: Session,user : dict):
    """Get all orders for the authenticated user."""
    logger.info(f"Fetching orders for user {user['user_id']}.")
    order = db.query(Orders).filter(user["user_id"] == Orders.user_id).all()
    logger.info(f"Fetched {len(order)} orders for user {user['user_id']}.")
    return List_Of_Orders(
        order_by_user= [
            Order_Get(
                status=o.status,
                total_amt=o.total_amt,
                created_at=o.created_at,
                order_id=o.id
            )
            for o in order
        ]
        )

def get_order_details(order_id: int, db: Session, user: dict):
    """Get details of a specific order for the authenticated user."""
    logger.info(f"Fetching order details for order {order_id} and user {user['user_id']}.")
    order = db.query(Orders).filter(Orders.id == order_id).first()
    if not order:
        logger.warning(f"Order {order_id} not found.")
        raise HTTPException(404, "Order not found")
    if order.user_id != user["user_id"]:
        logger.warning(f"User {user['user_id']} not authorized to access order {order_id}.")
        raise HTTPException(403, "Not authorized")
    items = db.query(Order_Items).filter(Order_Items.order_id == order_id).all()
    logger.info(f"Fetched {len(items)} items for order {order_id}.")
    return {
        "order_id": order.id,
        "status": order.status,
        "total_amt": order.total_amt,
        "items": [
            {
                "product_id": i.product_id,
                "qty": i.qty,
                "price": i.price
            }
            for i in items
        ]
    }

def cancel_order(order_id: int, db: Session, user: dict):
    """Cancel an order for the authenticated user if allowed."""
    logger.info(f"User {user['user_id']} requests cancellation for order {order_id}.")
    order = db.query(Orders).filter(Orders.id == order_id).first()
    if not order:
        logger.warning(f"Order {order_id} not found for cancellation.")
        raise HTTPException(404, "Order not found")
    if order.user_id != user["user_id"]:
        logger.warning(f"User {user['user_id']} not authorized to cancel order {order_id}.")
        raise HTTPException(403, "Not authorized")
    if order.status not in ["PLACED", "CONFIRMED"]:
        logger.warning(f"Order {order_id} cannot be cancelled due to status {order.status}.")
        raise HTTPException(400, "Cannot cancel this order")
    order.status = "CANCELLED"
    # Restore stock
    try:
        items = db.query(Order_Items).filter(Order_Items.order_id == order_id).all()
        for item in items:
            product = db.query(Products).filter(Products.id == item.product_id).first()
            product.stock += item.qty
        db.commit()
        logger.info(f"Order {order_id} cancelled and stock restored.")
    except HTTPException as e:
        db.rollback()
        logger.warning(f"Order cancellation failed: {str(e)}")
        pass
    except Exception as e:
        db.rollback()
        logger.error(f"Unexpected error during order cancellation: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
    return {"message": "Order cancelled successfully"}

#------------------------------USER ENDING-------------------------------

#-------------------------ADMIN-------------------------------------------

def get_and_view_order(db : Session, user : dict = Depends(admin_verify)):
    """Admin: Get all orders in the system."""
    logger.info(f"Admin {user.get('user_id', 'N/A')} fetching all orders.")
    orders = db.query(Orders).all()
    logger.info(f"Fetched {len(orders)} orders for admin view.")
    return [
        {
            "order_id": o.id,
            "user_id": o.user_id,
            "total_amt": o.total_amt,
            "status": o.status,
            "created_at": o.created_at
        }
        for o in orders
    ]


def get_order_admin(order_id: int, db: Session, user: dict = Depends(admin_verify)):
    """Admin: Get details of a specific order."""
    logger.info(f"Admin {user.get('user_id', 'N/A')} fetching order {order_id}.")
    order = db.query(Orders).filter(Orders.id == order_id).first()
    if not order:
        logger.warning(f"Order {order_id} not found for admin.")
        raise HTTPException(404, "Order not found")
    items = db.query(Order_Items).filter(Order_Items.order_id == order_id).all()
    logger.info(f"Fetched {len(items)} items for order {order_id} (admin).")
    return {
        "order_id": order.id,
        "user_id": order.user_id,
        "status": order.status,
        "total_amt": order.total_amt,
        "items": [
            {
                "product_id": i.product_id,
                "qty": i.qty,
                "price": i.price
            }
            for i in items
        ]
    }


def confirm_order(order_id: int, db: Session, user: dict = Depends(admin_verify)):
    """Admin: Confirm an order (set status to CONFIRMED)."""
    logger.info(f"Admin {user.get('user_id', 'N/A')} confirming order {order_id}.")
    try:
        order = db.query(Orders).filter(Orders.id == order_id).first()
        if not order:
            logger.warning(f"Order {order_id} not found for confirmation.")
            raise HTTPException(404, "Order not found")
        if order.status != "PLACED":
            logger.warning(f"Order {order_id} cannot be confirmed due to status {order.status}.")
            raise HTTPException(400, "Order cannot be confirmed")
        order.status = "CONFIRMED"
        db.commit()
        logger.info(f"Order {order_id} confirmed by admin.")
        return {"message": "Order confirmed"}
    except HTTPException:
        db.rollback()
        logger.warning(f"Order confirmation failed for order {order_id}.")
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Unexpected error during order confirmation: {str(e)}")
        raise HTTPException(500, str(e))

def ship_order(order_id: int, db: Session, user: dict = Depends(admin_verify)):
    """Admin: Mark an order as SHIPPED."""
    logger.info(f"Admin {user.get('user_id', 'N/A')} shipping order {order_id}.")
    try:
        order = db.query(Orders).filter(Orders.id == order_id).first()
        if not order:
            logger.warning(f"Order {order_id} not found for shipping.")
            raise HTTPException(404, "Order not found")
        if order.status != "CONFIRMED":
            logger.warning(f"Order {order_id} must be confirmed before shipping.")
            raise HTTPException(400, "Order must be confirmed first")
        order.status = "SHIPPED"
        db.commit()
        logger.info(f"Order {order_id} shipped by admin.")
        return {"message": "Order shipped"}
    except HTTPException:
        db.rollback()
        logger.warning(f"Order shipping failed for order {order_id}.")
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Unexpected error during order shipping: {str(e)}")
        raise HTTPException(500, str(e))

def deliver_order(order_id: int, db: Session, user: dict = Depends(admin_verify)):
    """Admin: Mark an order as DELIVERED."""
    logger.info(f"Admin {user.get('user_id', 'N/A')} delivering order {order_id}.")
    try:
        order = db.query(Orders).filter(Orders.id == order_id).first()
        if not order:
            logger.warning(f"Order {order_id} not found for delivery.")
            raise HTTPException(404, "Order not found")
        if order.status != "SHIPPED":
            logger.warning(f"Order {order_id} must be shipped before delivery.")
            raise HTTPException(400, "Order must be shipped first")
        order.status = "DELIVERED"
        db.commit()
        logger.info(f"Order {order_id} delivered by admin.")
        return {"message": "Order delivered"}
    except HTTPException:
        db.rollback()
        logger.warning(f"Order delivery failed for order {order_id}.")
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Unexpected error during order delivery: {str(e)}")
        raise HTTPException(500, str(e))

def admin_cancel_order(order_id: int, db: Session, user: dict = Depends(admin_verify)):
    """Admin: Cancel an order and restore stock if applicable."""
    logger.info(f"Admin {user.get('user_id', 'N/A')} cancelling order {order_id}.")
    try: 
        order = db.query(Orders).filter(Orders.id == order_id).first()
        if not order:
            logger.warning(f"Order {order_id} not found for admin cancellation.")
            raise HTTPException(404, "Order not found")
        if order.status == "DELIVERED":
            logger.warning(f"Order {order_id} already delivered, cannot cancel.")
            raise HTTPException(400, "Cannot cancel delivered order")
        order.status = "CANCELLED"
        # Restore stock
        items = db.query(Order_Items).filter(Order_Items.order_id == order_id).all()
        for item in items:
            product = db.query(Products).filter(Products.id == item.product_id).first()
            product.stock += item.qty
        db.commit()
        logger.info(f"Order {order_id} cancelled by admin and stock restored.")
        return {"message": "Order cancelled by admin"}
    except HTTPException:
        db.rollback()
        logger.warning(f"Order admin cancellation failed for order {order_id}.")
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Unexpected error during admin order cancellation: {str(e)}")
        raise HTTPException(500, str(e))

def add_product(productReq: ProductAddModel, db: Session, user: dict = Depends(admin_verify)):
    """Admin: Add a new product to inventory."""
    logger.info(f"Admin {user.get('user_id', 'N/A')} adding product {productReq.name}.")
    try:
        product = Products(
            name=productReq.name,
            price=productReq.price,
            stock=productReq.stock,
            created_at=datetime.now()
        )
        db.add(product)
        db.commit()
        logger.info(f"Product {productReq.name} added by admin.")
        return {"message": "Product added"}
    except HTTPException:
        db.rollback()
        logger.warning(f"Product add failed for {productReq.name}.")
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Unexpected error during product add: {str(e)}")
        raise HTTPException(500, str(e))
    
#-------------------ADMIN ENDED------------------------------------------