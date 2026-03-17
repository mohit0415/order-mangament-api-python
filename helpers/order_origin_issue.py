from fastapi.middleware.cors import CORSMiddleware

def origin_issues(originObj):
    origins = [
    'http://localhost:5173'
    ]

    originObj.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    )





