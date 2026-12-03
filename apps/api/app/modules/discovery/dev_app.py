from app.main import create_app
from app.modules.discovery.router import router

app = create_app()
app.include_router(router)
