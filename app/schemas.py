from pydantic import BaseModel, ValidationError, Field, model_validator
from datetime import date
from typing import Literal


class LineItem(BaseModel):
    description:str
    quantity:float
    unit_price:float
    amount:float


class InvoiceSchema(BaseModel):
    invoice_number: str
    vendor_name: str
    vendor_email: str | None = None
    customer_name: str
    issue_date: date
    due_date: date | None = Field(default=None, description="Due date for the invoice payment. Null if not shown on the invoice.")
    currency: str
    line_items: list[LineItem]
    subtotal: float
    tax: float
    total: float = Field(description="Total amount of the invoice, including tax.")
    category:Literal["software", "hosting", "travel", "office", "professional_services", "marketing", "other"] = Field(description="Always required, never null. software = apps, subscriptions. hosting = servers, domains. travel = flights, hotels, taxis. office = paper, toner, stationery. professional_services = legal, accounting, consulting. marketing = design, branding, ads. Choose the closest match. Use other only if none fit.")
    @model_validator(mode="after")
    def check_total(self):
        if self.subtotal + self.tax != self.total:
            raise ValueError("math is wrong")
        return self


if __name__ == "__main__":
    try:
        invoice = InvoiceSchema(
            invoice_number="DC-214",
            vendor_name="DesignCo Studio",
            vendor_email="accounts@designco.example",
            customer_name="Pixel Studio",
            issue_date="2026-11-01",
            due_date="2026-11-30",
            currency="INR",
            line_items=[
                LineItem(description="Logo design", quantity=1, unit_price=8000, amount=8000),
            ],
            subtotal=8000,
            tax=0.0,
            total=8000.0,
            category="marketing"
        )
        print(invoice)
    except ValidationError as e:
        print(e)
