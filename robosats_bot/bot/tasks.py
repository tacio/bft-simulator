import asyncio
import logging
from telegram.ext import ContextTypes
from api.client import RoboSatsClient
from config import settings

logger = logging.getLogger(__name__)

async def monitor_orders(context: ContextTypes.DEFAULT_TYPE):
    """Background task to poll RoboSats API for order status changes."""
    if 'active_orders' not in context.bot_data:
        context.bot_data['active_orders'] = set()

    # Store order states to detect transitions
    if 'order_states' not in context.bot_data:
        context.bot_data['order_states'] = {}

    active_orders = list(context.bot_data['active_orders'])
    if not active_orders:
        return

    client = RoboSatsClient(
        onion_url=settings.ROBOSATS_ONION_URL,
        proxy_url=settings.TOR_PROXY_URL,
        robot_token=settings.ROBOT_TOKEN
    )

    # Store processed message IDs to avoid duplicates
    if 'processed_messages' not in context.bot_data:
        context.bot_data['processed_messages'] = {}

    try:
        for chat_id, order_id in active_orders:
            try:
                # 1. Poll Order Status
                order_data = await client.get_order_status(order_id)
                current_status = order_data.get("status")

                previous_status = context.bot_data['order_states'].get(order_id)

                if current_status != previous_status:
                    # State transition occurred, notify user
                    message = f"Order {order_id} status updated to: {current_status}"
                    await context.bot.send_message(chat_id=chat_id, text=message)
                    context.bot_data['order_states'][order_id] = current_status

                    # If order is completed or cancelled, remove from active monitoring
                    if current_status in ["completed", "cancelled", "expired"]:
                        context.bot_data['active_orders'].remove((chat_id, order_id))
                        continue # No need to check chat for completed/cancelled orders

                # 2. Poll Chat Messages if a taker is found or in progress
                # Usually, chat is available when status is e.g. "in_progress" or "taker_found"
                if current_status in ["in_progress", "taker_found", "escrow_funded", "fiat_sent"]:
                    messages = await client.get_chat_messages(order_id)

                    if order_id not in context.bot_data['processed_messages']:
                        context.bot_data['processed_messages'][order_id] = set()

                    for msg in messages:
                        msg_id = msg.get("id")
                        if msg_id and msg_id not in context.bot_data['processed_messages'][order_id]:
                            sender = msg.get("sender", "Unknown")
                            text = msg.get("text", "")

                            # Bridge message to Telegram
                            chat_msg = f"💬 [Order {order_id}] {sender}: {text}"
                            await context.bot.send_message(chat_id=chat_id, text=chat_msg)

                            # Mark as processed
                            context.bot_data['processed_messages'][order_id].add(msg_id)

            except Exception as e:
                logger.error(f"Error polling order {order_id}: {e}")
    finally:
        await client.close()
