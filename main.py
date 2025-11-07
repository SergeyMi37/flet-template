import flet as ft
import os
from main_page import MainPage
from settings import SettingsPage
from storage import SettingsStorage

def main(page: ft.Page):
    # Загружаем настройки для инициализации темы
    storage = SettingsStorage()
    settings = storage.load_settings()

    page.title = "Сундук с сокровищами"

    # Проверяем существование файла
    icon_path = "logo.png"
    if os.path.exists(icon_path):
        page.window_icon = icon_path
        print(f"Icon found: {icon_path}")
    else:
        print(f"Icon not found: {icon_path}")
        # Попробуйте абсолютный путь
        page.window_icon = os.path.abspath(icon_path)

    # page.window_icon = "logo.png"
    page.theme_mode = ft.ThemeMode.DARK if settings.get("theme") == "dark" else ft.ThemeMode.LIGHT
    page.window_width = 400
    page.window_height = 600

    # Запрос разрешений для геолокации и загрузки URL без HTTPS (важно для Android)
    async def request_permissions():
        # Для Android 11+ требуется явное разрешение на геолокацию
        # В веб-режиме Flet это обрабатывается автоматически
        permissions = [ft.PermissionType.LOCATION]
        # Для загрузки URL без HTTPS может потребоваться INTERNET разрешение
        if hasattr(ft.PermissionType, 'INTERNET'):
            permissions.append(ft.PermissionType.INTERNET)
        if hasattr(page, 'request_permissions'):
            await page.request_permissions(permissions)

    def route_change(route):
        page.views.clear()
        if page.route == "/":
            page.views.append(MainPage(page))
        elif page.route == "/settings":
            page.views.append(SettingsPage(page))
        page.update()

    def view_pop(view):
        page.views.pop()
        top_view = page.views[-1]
        page.go(top_view.route)

    # Обновляем иконку после полной инициализации
    def on_page_loaded(e):
        page.window_icon = "logo.png"
        page.update()
    
    page.on_load = on_page_loaded

    page.on_route_change = route_change
    page.on_view_pop = view_pop
    page.go("/")

    # Запрос разрешений при запуске
    page.run_task(request_permissions)

ft.app(target=main)