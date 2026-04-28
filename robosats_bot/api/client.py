import os
import httpx
from httpx_socks import AsyncProxyTransport
import secrets
from typing import Optional, Dict, Any, List

class RoboSatsClient:
    def __init__(self, onion_url: str, proxy_url: str, robot_token: str):
        self.onion_url = onion_url
        self.proxy_url = proxy_url
        self.robot_token = robot_token

        transport = AsyncProxyTransport.from_url(self.proxy_url)
        self.client = httpx.AsyncClient(
            transport=transport,
            base_url=self.onion_url,
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; rv:109.0) Gecko/20100101 Firefox/115.0",
                "Authorization": f"Token {self.robot_token}"
            }
        )

    async def get_info(self) -> Dict[str, Any]:
        """A simple method to check connectivity to RoboSats API."""
        try:
            response = await self.client.get("/api/info/")
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as e:
            print(f"Error fetching info: {e}")
            raise

    async def create_order(self, amount: float, currency: str, payment_method: str, premium: float) -> Dict[str, Any]:
        """Create a new order."""
        data = {
            "amount": amount,
            "currency": currency,
            "payment_method": payment_method,
            "premium": premium
        }
        try:
            response = await self.client.post("/api/orders/", json=data)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as e:
            print(f"Error creating order: {e}")
            raise

    async def get_order_status(self, order_id: str) -> Dict[str, Any]:
        """Get the status of an existing order."""
        try:
            response = await self.client.get(f"/api/orders/{order_id}/")
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as e:
            print(f"Error fetching order {order_id} status: {e}")
            raise

    async def get_chat_messages(self, order_id: str) -> List[Dict[str, Any]]:
        """Get chat messages for a specific order."""
        try:
            response = await self.client.get(f"/api/orders/{order_id}/chat/")
            response.raise_for_status()
            return response.json().get("messages", [])
        except httpx.HTTPError as e:
            print(f"Error fetching chat messages for order {order_id}: {e}")
            raise

    async def close(self):
        await self.client.aclose()
