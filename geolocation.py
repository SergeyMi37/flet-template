import flet as ft
import asyncio
import aiohttp

class GeolocationService:
    def __init__(self, page: ft.Page):
        self.page = page

    async def get_location(self):
        """Получение геолокации для Android"""
        try:
            # Для Android используем Web API геолокации через JavaScript
            # Это работает в веб-режиме Flet
            location = await self.page.run_javascript_async("""
                return new Promise((resolve, reject) => {
                    if (!navigator.geolocation) {
                        reject(new Error('Geolocation is not supported'));
                        return;
                    }
                    navigator.geolocation.getCurrentPosition(
                        (position) => {
                            resolve({
                                latitude: position.coords.latitude,
                                longitude: position.coords.longitude
                            });
                        },
                        (error) => {
                            reject(error);
                        },
                        {
                            enableHighAccuracy: true,
                            timeout: 10000,
                            maximumAge: 300000
                        }
                    );
                });
            """)
            return location
        except Exception as e:
            print(f"Ошибка получения геолокации: {e}")
            # Возвращаем тестовые координаты если геолокация недоступна
            return {"latitude": 55.7558, "longitude": 37.6173}

    async def send_coordinates(self, url: str, latitude: float, longitude: float):
        """Отправка координат по GET запросу"""
        try:
            # full_url = f"{url}?lat={latitude}&lon={longitude}"
            full_url = f"{url}~lat~{latitude}~lon~{longitude}"
            async with aiohttp.ClientSession() as session:
                async with session.get(full_url) as response:
                    print(f"Координаты отправлены: {full_url}, статус: {response.status}")
                    return response.status == 200
        except Exception as e:
            print(f"Ошибка отправки координат: {e}")
            return False