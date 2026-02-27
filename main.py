from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from typing import Dict

app = FastAPI(title="Expense Manager API")

# -----------------------
# مدل‌ها (Schemas)
# -----------------------
class ExpenseCreate(BaseModel):
    description: str = Field(..., min_length=1, description="Expense description")
    amount: float = Field(..., gt=0, description="Expense amount (must be > 0)")


class Expense(ExpenseCreate):
    id: int = Field(..., ge=1, description="Unique numeric ID")


# -----------------------
# دیتابیس داخل حافظه (In-Memory)
# -----------------------
# کلید: id  مقدار: Expense
expenses: Dict[int, Expense] = {}


def get_next_id() -> int:
    """یک ID جدید یکتا تولید می‌کند (ساده‌ترین روش)."""
    if not expenses:
        return 1
    return max(expenses.keys()) + 1


# -----------------------
# CRUD Endpoints
# -----------------------

# 1) ایجاد هزینه جدید (POST)
@app.post("/expenses", response_model=Expense, status_code=status.HTTP_201_CREATED)
def create_expense(payload: ExpenseCreate):
    new_id = get_next_id()
    expense = Expense(id=new_id, **payload.model_dump())
    expenses[new_id] = expense
    return expense


# 2) دریافت همه هزینه‌ها (GET)
@app.get("/expenses", response_model=list[Expense])
def list_expenses():
    return list(expenses.values())


# 3) دریافت یک هزینه با شناسه (GET)
@app.get("/expenses/{expense_id}", response_model=Expense)
def get_expense(expense_id: int):
    expense = expenses.get(expense_id)
    if not expense:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Expense not found"
        )
    return expense


# 4) ویرایش یک هزینه با شناسه (PUT)
@app.put("/expenses/{expense_id}", response_model=Expense)
def update_expense(expense_id: int, payload: ExpenseCreate):
    if expense_id not in expenses:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Expense not found"
        )

    updated = Expense(id=expense_id, **payload.model_dump())
    expenses[expense_id] = updated
    return updated


# 5) حذف یک هزینه با شناسه (DELETE)
@app.delete("/expenses/{expense_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_expense(expense_id: int):
    if expense_id not in expenses:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Expense not found"
        )

    del expenses[expense_id]
    return None