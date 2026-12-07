"""STARTER. The shape of an invoice, written as Pydantic models.

The model's reply must fit this shape exactly, or Pydantic says precisely
what's wrong, and Instructor sends that message back to the LLM to fix.
"""
from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field, model_validator


class LineItem(BaseModel):
    description: str
    quantity: Decimal = Field(gt=0)
    unit_price: Decimal = Field(ge=0)
    amount: Decimal = Field(ge=0, description="quantity x unit_price, before tax")


class Invoice(BaseModel):
    supplier: str = Field(description="Company that sent the invoice, as written in the From line")
    invoice_number: str = Field(description="Exactly as printed, e.g. 'DLT-2291'")
    # TODO (Lab CH04, step 2): add the remaining fields, with the right types:
    #   invoice_date  -> a date (YYYY-MM-DD)
    #   currency      -> only "INR", "USD", "EUR" or "GBP"   (hint: Literal[...])
    #   line_items    -> a list of LineItem, empty by default
    #   tax           -> money, 0 if none, never negative
    #   total         -> money, greater than 0

    # TODO (Lab CH04, step 4): add a @model_validator(mode="after") that checks
    # sum(line item amounts) + tax is within 2% of total, and raises ValueError
    # with a helpful message if not. Instructor sends that message to the LLM.
