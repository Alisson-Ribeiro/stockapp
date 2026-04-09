import json
from channels.generic.websocket import AsyncWebsocketConsumer


class QuoteConsumer(AsyncWebsocketConsumer):
    """
    WebSocket consumer para cotações em tempo real.
    Todos os clientes autenticados entram no grupo 'quotes'.
    """
    GROUP_NAME = 'quotes'

    async def connect(self):
        if not self.scope['user'].is_authenticated:
            await self.close()
            return

        await self.channel_layer.group_add(self.GROUP_NAME, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.GROUP_NAME, self.channel_name)

    # Mensagem recebida do grupo Redis → envia ao browser
    async def quote_update(self, event):
        await self.send(text_data=json.dumps({
            'symbol': event['symbol'],
            'display_symbol': event['display_symbol'],
            'price': event['price'],
            'change_pct': event['change_pct'],
            'change_abs': event['change_abs'],
            'volume': event['volume'],
            'high': event['high'],
            'low': event['low'],
        }))
