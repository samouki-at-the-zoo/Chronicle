class OpenaiError:

    def api_error(e):
        print(f"OpenAI API returned an API Error: {e}")

    def api_error_retry(e):
        print(f"Caught an APIError: {e}. Too many exceptions. Giving up.")

    def api_error_too_many_exceptions(e):
        print(f"Caught an APIError: {e}. Waiting 10 seconds and then trying again...")

    def service_unavailable(e):
        print(f"OpenAI API returned an ServiceUnavailable Error: {e}")

    def service_unavailable_retry(e):
        print(
            f"Caught a ServiceUnavailable error: {e}. Waiting 10 seconds and then trying again..."
        )

    def service_unavailable_too_many_exceptions(e):
        print(
            f"Caught a ServiceUnavailable error: {e}. Too many exceptions. Giving up."
        )

    def connetction_error(e):
        print(f"Failed to connect to OpenAI API: {e}")

    def failed_to_connect(e):
        print(f"Failed to connect to OpenAI API: {e}")

    def exceeded_rate_limit(e):
        print(f"OpenAI API request exceeded rate limit: {e}")

    def invalid_request(e):
        print(
            f"Received a InvalidRequestError. Request likely too long; cutting 10% of the text and trying again. {e}"
        )
