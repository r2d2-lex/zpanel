import argparse
import os

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from prometheus_fastapi_instrumentator import Instrumentator
from fastapi.staticfiles import StaticFiles

from core.config import settings
import logging
logger = logging.getLogger(__name__)

from cipher import main_with_password_input, main_with_password_generation

from common import BASE_DIR
from items.views import router as items_router
from hosts.views import router as hosts_router
from monitoring.views import router as monitoring_router
from settings.views import router as settings_router
from images.views import router as images_router
from auth.views import router as auth_router

app = FastAPI()
Instrumentator().instrument(app).expose(app)
app.include_router(auth_router)
app.include_router(items_router)
app.include_router(hosts_router)
app.include_router(monitoring_router)
app.include_router(settings_router)
app.include_router(images_router)
app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, 'static')), name="static")

if settings.middleware.origins:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.middleware.origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Создайте пароль и получите его хэш.')
    parser.add_argument('--hash', action='store_true', help='Команда для получения хэш от пароля')
    parser.add_argument('--genpass', action='store_true', help='Команда для генерации hash пароля')
    args = parser.parse_args()
    if args.hash:
        main_with_password_input()
    elif args.genpass:
        main_with_password_generation()
    else:
        uvicorn.run('main:app', reload=True)
