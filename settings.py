import flet as ft
import asyncio
import aiohttp
from geolocation import GeolocationService
from storage import SettingsStorage

class SettingsPage(ft.View):
    def __init__(self, page: ft.Page):
        super().__init__()
        self.page = page
        self.route = "/settings"
        self.geolocation_service = GeolocationService(page)
        self.storage = SettingsStorage()

        # Загружаем сохраненные настройки
        self.settings = self.storage.load_settings()

        self.theme_switch = ft.Switch(
            label="Темная тема",
            value=self.settings.get("theme") == "dark",
            on_change=self.change_theme
        )
        self.notifications_switch = ft.Switch(
            label="Уведомления",
            value=self.settings.get("notifications", True)
        )
        self.language_dropdown = ft.Dropdown(
            label="Язык",
            options=[
                ft.dropdown.Option("Русский"),
                ft.dropdown.Option("English"),
            ],
            value=self.settings.get("language", "Русский")
        )

        self.url_field = ft.TextField(
            label="URL для отправки координат",
            value=self.settings.get("geolocation_url", ""),
            width=300
        )
        self.url_base_field = ft.TextField(
            label="UrlBase",
            value=self.settings.get("url_base", ""),
            width=300
        )
        self.interval_field = ft.TextField(
            label="Периодичность отправки (сек)",
            value=str(self.settings.get("geolocation_interval", 60)),
            width=300
        )
        self.send_switch = ft.Switch(
            label="Включить отправку координат",
            value=self.settings.get("geolocation_enabled", False),
            on_change=self.toggle_sending
        )

        self.save_button = ft.ElevatedButton("Сохранить", on_click=self.save_settings)
        self.back_button = ft.ElevatedButton("Назад", on_click=self.go_back)

        self.sending_task = None

        # Запускаем отправку если она была включена
        # self.page.run_task(self.start_sending_async)

        self.controls = [
            ft.Container(
                content=ft.Column(
                    [
                        ft.Text("Настройки", size=30, weight=ft.FontWeight.BOLD),
                        self.theme_switch,
                        self.notifications_switch,
                        self.language_dropdown,
                        ft.Text("Отправка гео координат", size=20, weight=ft.FontWeight.BOLD),
                        self.url_field,
                        self.interval_field,
                        self.send_switch,
                        ft.Text("Основная страница", size=20, weight=ft.FontWeight.BOLD),
                        self.url_base_field,
                        ft.Row([self.back_button, self.save_button], alignment=ft.MainAxisAlignment.CENTER),
                    ],
                    alignment=ft.MainAxisAlignment.CENTER,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                alignment=ft.alignment.center,
                padding=20,
            )
        ]

    def change_theme(self, e):
        self.page.theme_mode = ft.ThemeMode.DARK if e.control.value else ft.ThemeMode.LIGHT
        self.page.update()

    def toggle_sending(self, e):
        if e.control.value:
            self.page.run_task(self.start_sending_async)
        else:
            self.stop_sending()

    async def send_coordinates(self):
        try:
            # Получение реальной геолокации
            location = await self.geolocation_service.get_location()
            latitude = location.get('latitude', 55.7558)
            longitude = location.get('longitude', 37.6173)

            if self.url_field.value:
                success = await self.geolocation_service.send_coordinates(
                    self.url_field.value, latitude, longitude
                )
                if success:
                    print(f"Координаты отправлены: lat={latitude}, lon={longitude}")
                else:
                    print("Ошибка отправки координат")
        except Exception as ex:
            print(f"Ошибка отправки: {ex}")

    async def sending_loop(self):
        while self.send_switch.value:
            await self.send_coordinates()
            try:
                interval = int(self.interval_field.value) if self.interval_field.value else 60
            except ValueError:
                interval = 60
            await asyncio.sleep(interval)

    async def start_sending_async(self):
        if self.sending_task is None or self.sending_task.done():
            self.sending_task = asyncio.create_task(self.sending_loop())

    def stop_sending(self):
        if self.sending_task and not self.sending_task.done():
            self.sending_task.cancel()
            self.sending_task = None

    def save_settings(self, e):
        # Сохраняем текущие значения в словарь настроек
        self.settings["theme"] = "dark" if self.theme_switch.value else "light"
        self.settings["notifications"] = self.notifications_switch.value
        self.settings["language"] = self.language_dropdown.value
        self.settings["geolocation_url"] = self.url_field.value or ""
        self.settings["url_base"] = self.url_base_field.value or ""
        try:
            self.settings["geolocation_interval"] = int(self.interval_field.value) if self.interval_field.value else 60
        except ValueError:
            self.settings["geolocation_interval"] = 60
        self.settings["geolocation_enabled"] = self.send_switch.value

        # Сохраняем в файл
        if self.storage.save_settings(self.settings):
            self.page.snack_bar = ft.SnackBar(ft.Text("Настройки сохранены!"))
        else:
            self.page.snack_bar = ft.SnackBar(ft.Text("Ошибка сохранения настроек!"))
        self.page.snack_bar.open = True
        self.page.update()

    def go_back(self, e):
        self.page.go("/")

    def __del__(self):
        # Очистка при уничтожении объекта
        if hasattr(self, 'sending_task') and self.sending_task:
            if not self.sending_task.done():
                self.sending_task.cancel()