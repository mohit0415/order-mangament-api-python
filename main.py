from fastapi import FastAPI
from controllers.indexControllers import router as order_manage_router
from helpers.order_origin_issue import origin_issues

myapp = FastAPI()

app = origin_issues(myapp)

def main():
    print("Hello from order-mangament-api-python!")
    app.include_router(order_manage_router)

    # include other routers if needed

    print("Other routers if required..")

if __name__ == "__main__":
    main()
