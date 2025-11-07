import flet as ft
import flet_webview as fwv
from storage import SettingsStorage

class MainPage(ft.View):
    def __init__(self, page: ft.Page):
        super().__init__()
        self.page = page
        self.route = "/"

        self.storage = SettingsStorage()
        settings = self.storage.load_settings()
        url_base = settings.get("url_base", "")

        # WebView с включенным JavaScript по умолчанию
        self.web_view = fwv.WebView(
            url=url_base,
            expand=True,
            visible=False,
            enable_javascript=True  # ✅ Включаем JavaScript
        )
        
        self.splash_image = ft.Image(
            src="main.png",
            fit=ft.ImageFit.CONTAIN,
            expand=True
        )

        self.webview_container = ft.Container(
            content=ft.Text("Нажмите 'Показать в WebView' для загрузки содержимого."),
            alignment=ft.alignment.center,
            expand=True
        )

        self.url_base = url_base
        self.menu = ft.PopupMenuButton(
            icon=ft.Icon(name="menu"),
            items=[
                ft.PopupMenuItem(text="Показать в окне", on_click=self.show_content),
                ft.PopupMenuItem(text="Показать в WebView", on_click=self.show_in_webview),
                ft.PopupMenuItem(text="Настройки", on_click=self.go_to_settings),
                ft.PopupMenuItem(text="Выход", on_click=self.exit_app),
            ]
        )

        self.controls = [
            ft.Container(
                content=ft.Column(
                    [
                        ft.Row([self.menu], alignment=ft.MainAxisAlignment.START),
                        ft.Stack(
                            [
                                self.splash_image,
                                self.webview_container,
                                self.web_view
                            ],
                            expand=True
                        )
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
            self.web_view.visible = True
            self.webview_container.visible = False
            self.page.update()