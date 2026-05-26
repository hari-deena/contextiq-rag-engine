import time
import logging


logger = logging.getLogger(__name__)


def invoke_with_retry(
    chain,
    payload,
    retries: int = 3,
    delay: int = 2
):
    """
    Retry wrapper for LLM calls.
    """

    last_error = None

    for attempt in range(retries):

        try:

            return chain.invoke(
                payload
            )

        except Exception as e:

            last_error = e

            logger.warning(

                f"LLM attempt "
                f"{attempt + 1} failed: "
                f"{str(e)}"
            )

            time.sleep(delay)

    raise RuntimeError(

        f"LLM failed after "
        f"{retries} retries: "
        f"{str(last_error)}"
    )