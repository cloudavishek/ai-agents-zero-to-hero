"""SOLUTION. The shape of an invoice, written as Pydantic models.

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
    invoice_date: date = Field(description="ISO format YYYY-MM-DD")
    currency: Literal["INR", "USD", "EUR", "GBP"]
    line_items: list[LineItem] = Field(default_factory=list)
    tax: Decimal = Field(default=Decimal("0"), ge=0, description="Total tax; 0 if none or exempt")
    total: Decimal = Field(gt=0, description="Total of THIS invoice only, including tax")

    @model_validator(mode="after")
    def total_adds_up(self) -> "Invoice":
        """Catch the classic mistakes: picking the wrong 'total' line or dropping the tax."""
        if self.line_items:
            expected = sum(item.amount for item in self.line_items) + self.tax
            if abs(expected - self.total) > Decimal("0.02") * self.total:
                raise ValueError(
                    f"line items ({sum(i.amount for i in self.line_items)}) + tax ({self.tax}) "
                    f"= {expected}, but total is {self.total}. Use the total for THIS invoice only."
                )
        return self
