import logging
from telegram import Update
from telegram.ext import (
    ContextTypes,
    ConversationHandler,
    CommandHandler,
    MessageHandler,
    filters,
)
from api.client import RoboSatsClient
from config import settings

logger = logging.getLogger(__name__)

# Conversation states
AMOUNT, CURRENCY, PAYMENT_METHOD, PREMIUM = range(4)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send a message when the command /start is issued."""
    user = update.effective_user
    await update.message.reply_html(
        rf"Hi {user.mention_html()}! I'm the RoboSats Telegram Bot."
        "\nUse /create_order to start a new peer-to-peer trade."
    )

async def start_create_order(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Starts the create order conversation and asks for the amount."""
    await update.message.reply_text(
        "Let's create a new order. First, please enter the Amount you want to trade:"
    )
    return AMOUNT

async def get_amount(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Stores the amount and asks for currency."""
    text = update.message.text
    try:
        amount = float(text)
        context.user_data['amount'] = amount
        await update.message.reply_text(
            f"Amount set to {amount}. Now, please enter the Currency (e.g., USD, EUR):"
        )
        return CURRENCY
    except ValueError:
        await update.message.reply_text("Please enter a valid number for the amount.")
        return AMOUNT

async def get_currency(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Stores the currency and asks for payment method."""
    currency = update.message.text.upper()
    context.user_data['currency'] = currency
    await update.message.reply_text(
        f"Currency set to {currency}. Please enter the Payment Method (e.g., SEPA, CashApp):"
    )
    return PAYMENT_METHOD

async def get_payment_method(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Stores the payment method and asks for premium."""
    payment_method = update.message.text
    context.user_data['payment_method'] = payment_method
    await update.message.reply_text(
        f"Payment method set to {payment_method}. Finally, enter the Premium percentage (e.g., 2.5):"
    )
    return PREMIUM

async def get_premium(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Stores the premium and finalizes the order creation."""
    text = update.message.text
    try:
        premium = float(text)
        context.user_data['premium'] = premium

        amount = context.user_data['amount']
        currency = context.user_data['currency']
        payment_method = context.user_data['payment_method']

        # Notify user that we are creating the order
        await update.message.reply_text(
            f"Creating order: {amount} {currency} via {payment_method} at {premium}% premium..."
        )

        # Call RoboSats API
        client = RoboSatsClient(
            onion_url=settings.ROBOSATS_ONION_URL,
            proxy_url=settings.TOR_PROXY_URL,
            robot_token=settings.ROBOT_TOKEN
        )

        try:
            order_data = await client.create_order(amount, currency, payment_method, premium)
            order_id = order_data.get("id", "Unknown")
            invoice = order_data.get("invoice", "")

            # Save order ID to user data or persistent store for monitoring
            if 'active_orders' not in context.bot_data:
                context.bot_data['active_orders'] = set()
            context.bot_data['active_orders'].add((update.effective_chat.id, order_id))

            from telegram.helpers import escape_markdown

            safe_order_id = escape_markdown(str(order_id), version=2)

            await update.message.reply_text(
                rf"Order created successfully\! Order ID: {safe_order_id}" "\n"
                r"Maker Bond Invoice:" "\n"
                f"```\n{invoice}\n```",
                parse_mode='MarkdownV2'
            )
        except Exception as e:
            logger.error(f"Failed to create order: {e}")
            await update.message.reply_text("Failed to create order. Please check the logs.")
        finally:
            await client.close()

        return ConversationHandler.END
    except ValueError:
        await update.message.reply_text("Please enter a valid number for the premium.")
        return PREMIUM

async def cancel_order_creation(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Cancels and ends the conversation."""
    await update.message.reply_text("Order creation cancelled.")
    return ConversationHandler.END

def get_order_conversation_handler() -> ConversationHandler:
    return ConversationHandler(
        entry_points=[CommandHandler('create_order', start_create_order)],
        states={
            AMOUNT: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_amount)],
            CURRENCY: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_currency)],
            PAYMENT_METHOD: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_payment_method)],
            PREMIUM: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_premium)],
        },
        fallbacks=[CommandHandler('cancel', cancel_order_creation)],
    )
