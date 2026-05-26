import time
import logging


logger = logging.getLogger(__name__)


class LLMMonitor:
    """
    Tracks LLM execution metrics.
    """

    @staticmethod
    def start_timer():

        return time.time()

    @staticmethod
    def log_success(
        start_time: float
    ):

        duration = (
            time.time() - start_time
        )

        logger.info(

            f"LLM completed in "
            f"{duration:.2f}s"
        )

    @staticmethod
    def log_failure(
        start_time: float,
        error: Exception
    ):

        duration = (
            time.time() - start_time
        )

        logger.error(

            f"LLM failed after "
            f"{duration:.2f}s: "
            f"{str(error)}"
        )