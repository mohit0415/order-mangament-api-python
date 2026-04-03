from fastapi import FastAPI
from controllers.indexControllers import router as order_manage_router
from helpers.order_origin_issue import origin_issues
from limiters import limiter
from slowapi.errors import RateLimitExceeded
from slowapi import _rate_limit_exceeded_handler

myapp = FastAPI(
    title="Order Management API",
    description="""
    ## Order Management API
    This API allows users and admins to manage orders, products, and authentication for an e-commerce system.

    **Features:**
    - User and Admin authentication (JWT)
    - Place, view, and cancel orders
    - Admin order management (confirm, ship, deliver, cancel)
    - Product management (add products)
    - Rate limiting for endpoints
    """,
    version="1.0.0",
    contact={
        "name": "-> MOHIT SAI KUMAR - ELITE BACKEND DEVELOPER ",
        "email": "madireddymohit@gmail.com",
    },
    openapi_tags=[
        {
            "name": "Authentication",
            "description": "Endpoints for user/admin login and JWT token management."
        },
        {
            "name": "User Orders",
            "description": "Endpoints for users to create, view, and cancel their orders."
        },
        {
            "name": "Admin Orders",
            "description": "Admin endpoints for managing all orders and products."
        },
        {
            "name": "Products",
            "description": "Endpoints for product management."
        }
    ]
)

origin_issues(myapp)

myapp.state.limiter = limiter
myapp.add_exception_handler(RateLimitExceeded,_rate_limit_exceeded_handler)


myapp.include_router(order_manage_router)

def main():
    print("Hello from order-mangament-api-python!")
    

    # include other routers if needed

    print("Other routers if required..")

if __name__ == "__main__":
    main()
