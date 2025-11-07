import flet as ft
from storage import SettingsStorage

class MainPage(ft.View):
    def __init__(self, page: ft.Page):
        super().__init__()
        self.page = page
        self.route = "/"

        self.storage = SettingsStorage()
        settings = self.storage.load_settings()
        url_base = settings.get("url_base", "")

        self.webview = ft.Container(
            content=ft.Text("WebView не поддерживается в веб-режиме. Используйте мобильное приложение."),
            alignment=ft.alignment.center,
            expand=True
        )

        self.url_base = url_base
        self.show_button = ft.ElevatedButton("Показать в окне", on_click=self.show_content)
        self.webview_button = ft.ElevatedButton("Показать в WebView", on_click=self.show_in_webview)
        self.settings_button = ft.ElevatedButton("Настройки", on_click=self.go_to_settings)
        self.exit_button = ft.ElevatedButton("Выход", on_click=self.exit_app)

        self.controls = [
            ft.Container(
                content=ft.Column(
                    [
                        ft.Row([self.webview_button, self.show_button, self.settings_button, self.exit_button], alignment=ft.MainAxisAlignment.END),
                        self.webview,
                    ],
                    alignment=ft.MainAxisAlignment.START,
                    horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                ),
                alignment=ft.alignment.center,
                expand=True,
            )
        ]

    def go_to_settings(self, e):
        self.page.go("/settings")

    def exit_app(self, e):
        self.page.window.destroy()

    def show_content(self, e):
        if self.url_base:
            self.page.launch_url(self.url_base)

    def show_in_webview(self, e):
        if self.url_base:
            self.webview.content = ft.WebView(url=self.url_base)
            self.page.update()