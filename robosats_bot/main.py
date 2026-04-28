import logging
from telegram.ext import ApplicationBuilder, CommandHandler
from bot.handlers import get_order_conversation_handler, start
from bot.tasks import monitor_orders
from config import settings

# Enable logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

def main() -> None:
    """Start the bot."""
    if settings.TELEGRAM_BOT_TOKEN == "mock_token":
        logger.warning("Using mock token. Bot will fail to connect if token is invalid.")

    # Create the Application and pass it your bot's token.
    application = ApplicationBuilder().token(settings.TELEGRAM_BOT_TOKEN).build()

    # Add handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(get_order_conversation_handler())

    # Add background tasks via job_queue
    job_queue = application.job_queue
    if job_queue:
        # Poll every 10 seconds (adjust based on RoboSats API rate limits)
        job_queue.run_repeating(monitor_orders, interval=10, first=10)
    else:
        logger.error("Job queue not available. Background monitoring will not run.")

    # Run the bot until the user presses Ctrl-C
    application.run_polling()

if __name__ == "__main__":
    main()
