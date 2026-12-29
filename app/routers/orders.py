from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
from app.database import get_db
from app import models, schemas, auth

router = APIRouter(prefix="/orders", tags=["Orders & Reports"])


# 1. Create Order (with Atomic Transaction & Stock Deduction)
@router.post("/", response_model=schemas.OrderResponse, status_code=status.HTTP_201_CREATED)
def create_order(
    order_data: schemas.OrderCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    if not order_data.items:
        raise HTTPException(status_code=400, detail="Order must contain at least one item")

    try:
        new_order = models.Order(user_id=current_user.id, status="pending", total_amount=0.0)
        db.add(new_order)
        db.flush()  # Order ko ID mil jayegi, par abhi commit nahi hoga

        total_amount = 0.0

        for item in order_data.items:
            product = db.query(models.Product).filter(models.Product.id == item.product_id).first()
            if not product:
                raise HTTPException(status_code=404, detail=f"Product ID {item.product_id} not found")

            if product.stock_quantity < item.quantity:
                raise HTTPException(
                    status_code=400,
                    detail=f"Insufficient stock for '{product.name}'. Available: {product.stock_quantity}"
                )

            # Stock deduct karna
            product.stock_quantity -= item.quantity

            # Order item banana (purchase ke time ka price lock karke)
            item_total = product.price * item.quantity
            total_amount += item_total

            order_item = models.OrderItem(
                order_id=new_order.id,
                product_id=product.id,
                quantity=item.quantity,
                price_at_purchase=product.price
            )
            db.add(order_item)

        new_order.total_amount = total_amount
        db.commit()
        db.refresh(new_order)
        return new_order

    except HTTPException:
        db.rollback()
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Order failed: {str(e)}")


# 2. Get Order History (Logged-in user apne orders dekh sakega; Admin/Manager sabke)
@router.get("/", response_model=List[schemas.OrderResponse])
def get_orders(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    if current_user.role in ["admin", "manager"]:
        return db.query(models.Order).order_by(models.Order.created_at.desc()).all()
    return db.query(models.Order).filter(
        models.Order.user_id == current_user.id
    ).order_by(models.Order.created_at.desc()).all()


# 3. Cancel Order (aur stock wapas add karna!)
@router.put("/{order_id}/cancel", response_model=schemas.OrderResponse)
def cancel_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    order = db.query(models.Order).filter(models.Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    if order.user_id != current_user.id and current_user.role not in ["admin", "manager"]:
        raise HTTPException(status_code=403, detail="Not authorized to cancel this order")

    if order.status == "cancelled":
        raise HTTPException(status_code=400, detail="Order is already cancelled")

    try:
        # Stock wapas restore karna
        for item in order.items:
            product = db.query(models.Product).filter(models.Product.id == item.product_id).first()
            if product:
                product.stock_quantity += item.quantity

        order.status = "cancelled"
        db.commit()
        db.refresh(order)
        return order
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Cancel failed: {str(e)}")


# 4. Sales Summary Report (Admin/Manager only)
@router.get("/reports/sales-summary")
def get_sales_summary(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.require_roles(["admin", "manager"]))
):
    total_orders = db.query(func.count(models.Order.id)).filter(
        models.Order.status != "cancelled"
    ).scalar() or 0

    total_revenue = db.query(func.sum(models.Order.total_amount)).filter(
        models.Order.status != "cancelled"
    ).scalar() or 0.0

    cancelled_orders = db.query(func.count(models.Order.id)).filter(
        models.Order.status == "cancelled"
    ).scalar() or 0

    return {
        "total_active_orders": total_orders,
        "cancelled_orders": cancelled_orders,
        "total_revenue": round(total_revenue, 2)
    }