from decimal import Decimal
from typing import Annotated

from pydantic import PlainSerializer

# Kept exact as a Decimal inside the API and sent to the browser as a plain number, like 71.3.
OneDecimalNumber = Annotated[Decimal, PlainSerializer(float, return_type=float)]
